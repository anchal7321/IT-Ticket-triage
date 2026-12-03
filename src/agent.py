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

from config import AGENT_MODEL, TEXT_CHARS, TOP_K
from llm import call_tool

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
2. Look at the similar past tickets: which team finally fixed them, and did tickets like this bounce?
3. Compare the ticket's actual problem (not just its keywords) with the team scopes below.
4. Decide:
   - confirm: the rule's pick plausibly owns this problem. This is the default.
   - reroute: you have clear evidence another team owns it (scope match AND/OR most similar past
     tickets ended there). Wrongly moving a correct ticket is costly, so be conservative.
   - ask_for_details: the ticket is too vague to know which team owns it. List what to ask for
     (e.g. which feature/page, steps to reproduce, error text, version).

Rules: `team` must be copied exactly from the list. bounce_risk is your probability that the rule's
pick is wrong. Keep `reason` to one sentence.

TEAMS AND THEIR SCOPES:
{team_block}"""


def build_user_message(row, neighbours):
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
Final-team counts among them: {dict(votes.most_common())}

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


def triage(row, past_tickets, scopes, system_prompt, mock=False):
    neighbours = past_tickets.similar(row, k=TOP_K)
    out = call_tool(AGENT_MODEL, system_prompt, build_user_message(row, neighbours), DECISION_TOOL,
                    mock=mock, mock_fn=lambda: _mock(row, neighbours))
    decision, team = out["decision"], out["team"]
    if decision == "reroute" and (team not in scopes or team == row["rule_pick"]):
        decision, team = "confirm", row["rule_pick"]       # invalid reroute -> safest choice
    if decision != "reroute":
        team = row["rule_pick"]
    return dict(action=decision, team=team, risk=float(out["bounce_risk"]),
                missing_info="; ".join(out.get("missing_info", [])), reason=out["reason"])
