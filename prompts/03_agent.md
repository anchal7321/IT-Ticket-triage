# Step 3 — Build and tune the agent

Goal: get the agent as good as possible on 2025 data, then freeze it before the final test.

---

## Before you start
1. Terminal → project folder → `claude`.
2. Paste: `Pull the latest changes from GitHub. Show me the last 3 rows of results/CHANGELOG.md.`
   You should see Laura's `min_score` entry from Step 2.
3. Decide together who drives the laptop for this step. Tuning works best with one person typing and both discussing.

## 3.1 First run
Paste:
```
Run: python src/run_systems.py --split dev --sample 300 --systems agent
then: python src/evaluate.py --split dev
Explain the results vs. the pre-set bar (recall ≥ 40%, precision ≥ 25%, harm < 5%) and both baselines.
Then open results/examples_dev.csv and group the agent's mistakes into 3–5 failure types
(e.g. "rerouted because one keyword matched a neighbour", "missed a cross-team bounce").
For each type, give one example and one concrete change to the prompt in src/agent.py.
```
Write the first results in CHANGELOG as "Round 0".

## 3.2 Improve, up to 4 rounds
Pick the failure type that matters most (usually whatever raises **harm**, then **recall**). Paste,
replacing `<N>`:
```
Apply the change for failure type <N>. Re-run the agent on the SAME 300 dev tickets and evaluate.
Add a row to results/CHANGELOG.md: date, change, recall/precision/harm before -> after.
Keep the change only if harm stays under 5% and recall or precision improves.
```
Stop after 4 rounds even if you have more ideas. More rounds on the same 300 tickets starts
fitting to those tickets, and the final test would expose it.

## 3.3 Choose the risk threshold and freeze
Paste:
```
Using the risk-threshold sweep in results/report_dev.md, pick the threshold with the highest recall
that keeps harm under 5% and precision at or above 25%. Set RISK_THRESHOLD in src/evaluate.py,
write the reason in CHANGELOG.md, then run the agent and both baselines on a FRESH dev sample:
--sample 600 --seed 7 (mostly different tickets) to confirm the result holds.
Then add a row to CHANGELOG.md that says FROZEN with the final prompt version, TOP_K, model and threshold.
```

Optional quality check (before freezing): change AGENT_MODEL to `claude-sonnet-5-5`, run the same
300, and compare. Keep the bigger model only if the gain is clear and the team agrees on the cost.

## What a normal result looks like
- Agent flag rate somewhere around 5–25% of tickets.
- Harm under 5% (if it's higher, make the prompt more conservative about rerouting).
- The fresh 600-ticket check lands within a few points of the 300-ticket result.

## Worth a second look
- Recall and precision are both much worse on the fresh 600: tuning probably fit the first 300 too
  closely. Ask *"Which of our prompt changes might be too specific to the first 300 tickets?"*
- The agent almost never asks for details: fine for Bugzilla, which is detailed. The red team in Step 4 tests asking.
- Missing the bar is a valid result. Note why in CHANGELOG; that becomes an honest, strong slide.

## Finish and hand off
1. Confirm CHANGELOG has a **FROZEN** row.
2. Paste: `Commit and push src/, results/ and data/llm_cache.jsonl with the message "Step 3 agent frozen".`
   (The cache file holds saved Claude answers, so teammates don't pay for the same calls again.)
3. *"Agent frozen. Start the red team."*
