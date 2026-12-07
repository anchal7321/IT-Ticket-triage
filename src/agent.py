"""The Stop-the-Bounce triage agent (proposal, slide 3).

Four steps, in order:
  1. Read the rule's pick (the team the keyword automation chose).
  2. Retrieve similar past tickets and see where they were finally fixed.
  3. Check the team scopes (what each team owns).
  4. Decide: CONFIRM the pick, REROUTE to another team, or ASK_FOR_DETAILS.
Outputs: team, bounce-risk (0–1), missing information to request, one-line reason.

Steps 1–3 are done in Python (cheap, auditable); step 4 is Claude's judgment.
"""
from collections import Counter

from config import AGENT_MODEL, REVIEW_MODEL, TEXT_CHARS, TOP_K
from llm import call_tool

MIN_VOTES = 4    # similar past tickets that must back a reroute (matches the prompt's EVIDENCE RULE)
# Round 3 tried showing the agent the text classifier's opinion (and letting a >= MIN_CLF classifier
# vote pass the guard). It was not clearly better (same fixes, 5 more broken), so it is switched off.
USE_CLF = False
# Round 4: a stronger model (REVIEW_MODEL) double-checks every reroute that passed the guard.
USE_REVIEWER = True
MIN_CLF = 0.6    # used only when USE_CLF is on

_CLF_STEP = """
   Also read the text classifier's opinion: a statistical model trained on past tickets that gives
   each team a probability. It is usually right when it is confident (60% or more) and often wrong
   when it is not."""
_RULE_A = """- Reroute only if BOTH are true: (a) at least 4 of the similar past tickets were finally fixed by
  the new team, and (b) the new team's scope fits the ticket's actual problem."""
_RULE_A_CLF = """- Reroute only if BOTH are true: (a) at least 4 of the similar past tickets were finally fixed by
  the new team, OR the text classifier gives the new team 60% or more; and (b) the new team's scope
  fits the ticket's actual problem.
- The system automatically cancels any reroute that meets neither (a) condition, so do not propose one.
- When past tickets and the classifier both point to the same new team, that is the strongest evidence.
  When the classifier is confident about the rule's pick, that supports confirming."""

DECISION_TOOL = {
    "name": "submit_triage_decision",
    "description": "Submit the triage decision for one ticket.",
    "input_schema": {"type": "object", "properties": {
        "decision": {"type": "string", "enum": ["confirm", "reroute", "ask_for_details"]},
        "team": {"type": "string", "description": "Final team. Must be exactly a name from the team list. "
                                                  "For confirm, repeat the rule's pick."},
        "bounce_risk": {"type": "number", "description": "0 to 1: probability the rule's pick is wrong"},
        "missing_info": {"type": "array", "items": {"type": "string"},
                         "description": "Details to request from the customer (empty unless asking)"},
        "reason": {"type": "string", "description": "One sentence a supervisor can check quickly"},
    }, "required": ["decision", "team", "bounce_risk", "missing_info", "reason"]},
}


def build_system_prompt(scopes):
    team_block = "\n".join(f"- {t}: {d[:300] or '(no description)'}" for t, d in sorted(scopes.items()))
    return f"""You are a ticket-triage reviewer at a software support desk. Keyword rules have already
assigned each new ticket to a team. Your job is to catch wrong assignments BEFORE the ticket bounces
between teams, without disturbing assignments that are already right.

Work in four steps:
1. Read the rule's pick.
2. Look at the similar past tickets: which team finally fixed them, and did tickets like this bounce?{_CLF_STEP if USE_CLF else ''}
3. Compare the ticket's actual problem (not just its keywords) with the team scopes below.
4. Decide:
   - confirm: the rule's pick plausibly owns this problem. This is the default.
   - reroute: you have clear evidence another team owns it. Wrongly moving a correct ticket is
     costly, so be conservative.
   - ask_for_details: the ticket is too vague to know which team owns it. List what to ask for
     (e.g. which feature/page, steps to reproduce, error text, version).

EVIDENCE RULE (follow it strictly):
{_RULE_A_CLF if USE_CLF else _RULE_A}
- If 4 or more similar past tickets were fixed by the rule's pick, confirm.
- Your own reading of the scopes alone is NOT enough to reroute. Many teams overlap (for example
  Address Bar and Search, New Tab Page and Messaging System, Sidebar and Tabbed Browser); when
  either team could reasonably own the ticket, confirm the rule's pick.
- If the evidence is mixed, confirm. If the ticket is also too vague to judge, ask_for_details.

Rules: `team` must be copied exactly from the list. bounce_risk is your probability that the rule's
pick is wrong. Keep `reason` to one sentence.

TEAMS AND THEIR SCOPES:
{team_block}"""


def _clf_block(row, probs):
    if not probs:
        return ""          # no classifier: the message is exactly as in Round 2
    top = sorted(probs.items(), key=lambda kv: kv[1], reverse=True)[:3]
    lines = ", ".join(f"{t} {p:.0%}" for t, p in top)
    return (f"\nText classifier's opinion (top 3): {lines}. "
            f"Rule's pick ({row['rule_pick']}): {probs.get(row['rule_pick'], 0.0):.0%}.")


def build_user_message(row, neighbours, clf_probs=None):
    votes = Counter(n["final_team"] for n in neighbours)
    past = "\n".join(
        f"  {i+1}. [{n['similarity']}] \"{n['title']}\" -> fixed by {n['final_team']}"
        + (f" (bounced from {n['rule_pick']})" if n["bounced"] else "")
        for i, n in enumerate(neighbours))
    return f"""STEP 1 — Rule's pick: {row['rule_pick']}

NEW TICKET
Title: {row['title']}
Description:
{str(row['first_comment'])[:TEXT_CHARS] or '(empty)'}

STEP 2 — {len(neighbours)} most similar past tickets (similarity, title, final team):
{past}
Final-team counts among them: {dict(votes.most_common())}{_clf_block(row, clf_probs)}

Now do steps 3 and 4 and submit your decision."""


def _mock(row, neighbours):
    votes = Counter(n["final_team"] for n in neighbours)
    top, n = votes.most_common(1)[0]
    if len(str(row["first_comment"])) < 40:
        return dict(decision="ask_for_details", team=row["rule_pick"], bounce_risk=0.5,
                    missing_info=["steps to reproduce"], reason="mock: too vague")
    if top != row["rule_pick"] and n >= len(neighbours) / 2:
        return dict(decision="reroute", team=top, bounce_risk=n / len(neighbours), missing_info=[],
                    reason="mock: neighbours disagree")
    return dict(decision="confirm", team=row["rule_pick"], bounce_risk=0.1, missing_info=[], reason="mock")


def triage(row, past_tickets, scopes, system_prompt, clf=None, mock=False):
    neighbours = past_tickets.similar(row, k=TOP_K)
    probs = clf.probabilities(row) if (clf and USE_CLF) else {}   # out-of-fold on dev: never sees its own answer
    out = call_tool(AGENT_MODEL, system_prompt, build_user_message(row, neighbours, probs), DECISION_TOOL,
                    mock=mock, mock_fn=lambda: _mock(row, neighbours))
    decision, team = out["decision"], out["team"]
    if decision == "reroute" and (team not in scopes or team == row["rule_pick"]):
        decision, team = "confirm", row["rule_pick"]       # invalid reroute -> safest choice
    # Evidence guard (Step 3 Round 2): the prompt's EVIDENCE RULE is enforced in code, because the
    # model ignored it in 81 of 148 reroutes. A move needs at least MIN_VOTES of the similar past
    # tickets fixed by the new team (or, only when USE_CLF is on, the classifier >= MIN_CLF sure).
    votes = Counter(n["final_team"] for n in neighbours)[team]
    if decision == "reroute" and votes < MIN_VOTES and probs.get(team, 0.0) < MIN_CLF:
        decision, team = "confirm", row["rule_pick"]
    risk, reason, missing = float(out["bounce_risk"]), out["reason"], out.get("missing_info", [])
    # Senior review (Round 4): only reroutes reach the stronger model, so it costs little. The ticket
    # moves only if the reviewer independently picks the SAME new team; otherwise the rule's pick stands.
    if decision == "reroute" and USE_REVIEWER and not mock:
        proposal = (f"\n\nA first-pass reviewer proposed: REROUTE to {team}, because: {out['reason']}\n"
                    "You are the senior reviewer. Check this proposal against the evidence rule. "
                    "Answer by calling submit_triage_decision with your own decision.")
        rev = call_tool(REVIEW_MODEL, system_prompt, build_user_message(row, neighbours, probs) + proposal,
                        DECISION_TOOL)
        if rev["decision"] == "reroute" and rev["team"] == team:
            risk, reason = float(rev["bounce_risk"]), f"[senior agrees] {rev['reason']}"
        elif rev["decision"] == "ask_for_details":
            decision, risk, reason = "ask_for_details", float(rev["bounce_risk"]), f"[senior asks] {rev['reason']}"
            missing = rev.get("missing_info", [])
        else:
            decision, risk, reason = "confirm", float(rev["bounce_risk"]), f"[senior overruled] {rev['reason']}"
    if decision != "reroute":
        team = row["rule_pick"]
    return dict(action=decision, team=team, risk=risk, missing_info="; ".join(missing), reason=reason)
