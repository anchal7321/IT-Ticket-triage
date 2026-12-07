"""The three things the agent must beat (proposal, slide 4).

1. Keyword rules  — like Power Automate: each team owns a list of keywords learned from the
   2025 tickets; if another team's keywords clearly win, the ticket is moved there.
2. Text classifier — logistic regression on TF-IDF of the title + first comment, trained on the
   2025 tickets (the standard "simple model" a data team would try first; no API calls).
3. Plain AI model — Claude with ONLY the ticket text and the list of team names:
   no past cases, no team scopes, no rule pick.
"""
import re
from collections import Counter

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline

from config import BASELINE_MODEL
from llm import call_tool
from retrieval import ticket_text

TOKEN = re.compile(r"[a-z][a-z0-9\-\.]{2,}")
STOP = set("the and for with when not this that from are was but can after does into have has should "
           "url steps reproduce expected actual results firefox mozilla build user agent version "
           "bug issue problem windows linux mac".split())
# Words from the testers' bug-report form ("Affected versions:", "Tested platforms: macOS, Ubuntu",
# "Created attachment ..."). They describe how a ticket was written, not what it is about, and pulled
# form-style tickets to whichever team receives most of them. A human rule-writer would never pick them.
STOP |= set("affected unaffected platform platforms tested found preconditions prerequisites "
            "macos ubuntu versions nightly attachment created".split())


def _rule_word(t):
    # A word a rule-writer would type: no letter+digit mixes (IDs, "fx136"), at most one dot (no pref names)
    return not (re.search(r"\d", t) and re.search(r"[a-z]", t)) and t.count(".") <= 1


def tokens(text):
    toks = (t.rstrip(".-") for t in TOKEN.findall(str(text).lower()))
    return [t for t in toks if len(t) >= 3 and t not in STOP and _rule_word(t)]


class KeywordRules:
    def __init__(self, dev_df, per_team=15, min_score=8, min_tickets=10):
        self.min_score = min_score
        team_counts, all_counts = {}, Counter()
        for team, title, comment in zip(dev_df.final_team, dev_df.title, dev_df.first_comment):
            toks = set(tokens(title)) | set(tokens(str(comment)[:300]))
            team_counts.setdefault(team, Counter()).update(toks)
            all_counts.update(toks)
        n_all = sum(all_counts.values())
        self.keywords = {}
        for team, c in team_counts.items():
            n_team = sum(c.values())
            # smoothed log-odds: words much more common in this team than overall
            score = {w: np.log((c[w] + 1) / (n_team + 1)) - np.log((all_counts[w] + 1) / (n_all + 1))
                     for w in c if c[w] >= min_tickets}  # c[w] = number of this team's tickets with w
            self.keywords[team] = set(sorted(score, key=score.get, reverse=True)[:per_team])

    def review(self, row):
        title, body = set(tokens(row["title"])), set(tokens(str(row["first_comment"])[:300]))
        scores = {t: 2 * len(kw & title) + len(kw & body) for t, kw in self.keywords.items()}
        best = max(scores, key=scores.get)
        current = scores.get(row["rule_pick"], 0)
        if best != row["rule_pick"] and scores[best] >= self.min_score and scores[best] > current:
            return dict(action="reroute", team=best, risk=1.0, reason=f"keywords favour {best}")
        return dict(action="confirm", team=row["rule_pick"], risk=0.0, reason="keywords agree / too weak")


class TextClassifier:
    """Logistic regression: ticket text -> final team, learned from the 2025 (dev) tickets.

    Reroutes only when it is confident (top probability >= min_conf) that another team is right.
    Dev tickets are scored with 5-fold out-of-fold predictions, so a ticket is never scored by a
    model that saw its own answer. Test and red-team tickets use one model fit on all of dev.
    """

    def __init__(self, dev_df, min_conf=0.6, C=5.0, folds=5, seed=0):
        self.min_conf = min_conf
        self.C = C
        texts = dev_df.apply(ticket_text, axis=1).tolist()
        labels = dev_df.final_team.tolist()
        self.model = self._fit(texts, labels)
        # out-of-fold probabilities for every dev ticket, keyed by bug id
        self.oof = {}
        ids = dev_df.id.tolist()
        for train, held in KFold(folds, shuffle=True, random_state=seed).split(texts):
            m = self._fit([texts[i] for i in train], [labels[i] for i in train])
            probs = m.predict_proba([texts[i] for i in held])
            for i, p in zip(held, probs):
                self.oof[ids[i]] = dict(zip(m.classes_, p))

    def _fit(self, texts, labels):
        model = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.5, sublinear_tf=True, stop_words="english"),
            LogisticRegression(C=self.C, max_iter=2000))
        return model.fit(texts, labels)

    def probabilities(self, row):
        if row["id"] in self.oof:
            return self.oof[row["id"]]
        return dict(zip(self.model.classes_, self.model.predict_proba([ticket_text(row)])[0]))

    def review(self, row):
        probs = self.probabilities(row)
        best = max(probs, key=probs.get)
        p_pick = probs.get(row["rule_pick"], 0.0)
        risk = round(1 - p_pick, 3)   # model's chance that the rule's pick is wrong
        if best != row["rule_pick"] and probs[best] >= self.min_conf:
            return dict(action="reroute", team=best, risk=risk,
                        reason=f"classifier {probs[best]:.0%} {best} vs {p_pick:.0%} rule pick")
        reason = (f"classifier agrees ({p_pick:.0%})" if best == row["rule_pick"]
                  else f"classifier unsure: {probs[best]:.0%} {best}, below {self.min_conf:.0%}")
        return dict(action="confirm", team=row["rule_pick"], risk=risk, reason=reason)


PLAIN_TOOL = {
    "name": "route_ticket",
    "description": "Pick the team that should handle this ticket.",
    "input_schema": {"type": "object", "properties": {
        "team": {"type": "string", "description": "Exactly one team name from the list"},
        "reason": {"type": "string"}}, "required": ["team", "reason"]},
}


def plain_llm(row, team_names, mock=False):
    system = ("You route support tickets for a software company. Choose the single team that should "
              "handle the ticket.\nTeams:\n" + "\n".join(f"- {t}" for t in team_names))
    user = f"Title: {row['title']}\n\nDescription:\n{str(row['first_comment'])[:2500]}"
    out = call_tool(BASELINE_MODEL, system, user, PLAIN_TOOL, mock=mock,
                    mock_fn=lambda: {"team": team_names[hash(row["title"]) % len(team_names)], "reason": "mock"})
    team = out["team"] if out["team"] in team_names else row["rule_pick"]
    action = "confirm" if team == row["rule_pick"] else "reroute"
    return dict(action=action, team=team, risk=float(action == "reroute"), reason=out.get("reason", ""))
