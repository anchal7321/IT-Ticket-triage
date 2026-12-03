# Step 4 — Red team: vague, client-style tickets 

Goal: show how the agent behaves on messy tickets like a real customer writes. On vague ones, it
should ask for details instead of guessing. This answers the skeptical investor's question:
"Firefox bugs aren't customer tickets."

---

## Before you start
1. Terminal → project folder → `claude`.
2. Paste: `Pull the latest changes from GitHub and confirm the last CHANGELOG row says FROZEN.`
   If it doesn't say FROZEN, wait for Step 3. Running the red team early would mix tuning with testing.

## 4.1 Fix team names and grow the set to 40 tickets
The starter file has 25 tickets. Some team names in it were written before we had the real
component list, so the first task is matching them. Paste:
```
Open redteam/redteam_tickets.csv and data/processed/scopes.json.
1. Every rule_pick and expected_team must be an exact team name in scopes.json. Fix any that are not,
   choosing the closest real team, and tell me what you changed.
2. Add 15 more tickets so we have 40: 10 more vague ones (expected_action = ask_for_details) and
   5 clear client-style ones written the way a non-technical customer writes (no Firefox jargon).
   Write each from the team scopes, NOT from test.csv.
3. Show me the 15 new tickets in a table before saving.
```
Read the 15 new tickets. Do they sound like a real customer? Edit any that don't, then say
`Save them.`

## 4.2 Run it
Paste:
```
Run: python src/run_systems.py --split redteam  then  python src/evaluate.py --split redteam
For the agent, show 3 good "missing information" requests and any vague ticket it guessed on.
Save these examples to results/redteam_examples.md.
```

## What a normal result looks like
- The agent asks for details on most vague tickets; keyword rules and the plain model almost never do.
- On clear tickets, the agent usually picks the expected team.

## Worth a second look
- The agent guesses on most vague tickets: record it honestly. Don't change the agent prompt now,
  because the red team is a test, not tuning data. Note it as a limitation and possible next step.

## Finish and hand off
1. Paste: `Commit and push redteam/ and results/ with the message "Step 4 red team done".`
2. *"Red team done. Let's book a 30-min call for the final test (Step 5)."*
