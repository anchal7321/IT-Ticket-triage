"""The two things the agent must beat (proposal, slide 4).

1. Keyword rules  — like Power Automate: each team owns a list of keywords learned from the
   2025 tickets; if another team's keywords clearly win, the ticket is moved there.
2. Plain AI model — Claude with ONLY the ticket text and the list of team names:
   no past cases, no team scopes, no rule pick.
"""
import re
from collections import Counter

import numpy as np

from config import BASELINE_MODEL
from llm import call_tool

TOKEN = re.compile(r"[a-z][a-z0-9\-\.]{2,}")
STOP = set("the and for with when not this that from are was but can after does into have has should "
           "url steps reproduce expected actual results firefox mozilla build user agent version "
           "bug issue problem windows linux mac".split())


def tokens(text):
    return [t for t in TOKEN.findall(str(text).lower()) if t not in STOP]


class KeywordRules:
    def __init__(self, dev_df, per_team=15, min_score=3):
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
                     for w in c if c[w] >= 3}
            self.keywords[team] = set(sorted(score, key=score.get, reverse=True)[:per_team])

    def review(self, row):
        title, body = set(tokens(row["title"])), set(tokens(str(row["first_comment"])[:300]))
        scores = {t: 2 * len(kw & title) + len(kw & body) for t, kw in self.keywords.items()}
        best = max(scores, key=scores.get)
        current = scores.get(row["rule_pick"], 0)
        if best != row["rule_pick"] and scores[best] >= self.min_score and scores[best] > current:
            return dict(action="reroute", team=best, risk=1.0, reason=f"keywords favour {best}")
        return dict(action="confirm", team=row["rule_pick"], risk=0.0, reason="keywords agree / too weak")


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
