# Step 5 — The one final test run 

Goal: run the frozen agent once on the 3,201 tickets from 2026 it has never seen. This is the result we present.

---

## Before you start
1. One person shares their screen and drives; everyone else watches.
2. Terminal → project folder → `claude`.
3. Paste: `Pull the latest changes from GitHub. Show me the FROZEN row of results/CHANGELOG.md.`
4. Laptop plugged in and set not to sleep. This run takes about 20–40 minutes.

## 5.1 Run it
Paste:
```
Final test run. Confirm the prompt, TOP_K, model and RISK_THRESHOLD match the last FROZEN entry in
results/CHANGELOG.md. Tell me roughly how many API calls this will make. Then run:
python src/run_systems.py --split test --final
python src/evaluate.py --split test
Report: the results table, PASS/FAIL for every bar line, the 95% intervals, the segment table
(within-Firefox vs. cross-product, new-in-2026 components), the workflow estimate and whether the
stop rule triggered. Do not change any code after seeing these numbers.
```
Expect about 6,000 Claude calls (two AI systems × 2,992 tickets after removing General/Untriaged), about $2.70. Before running, check the API
spending limit at console.anthropic.com.

## What a normal result looks like
- Numbers within several points of the dev results from Step 3.
- Some PASS and maybe some FAIL lines. Both are fine to present; the grade rewards a sound, honest method.

## If something interrupts the run
- If it stops partway (Wi-Fi, laptop sleep), paste: *"The final run was interrupted. Fix only what
  stopped it, without changing any logic, and re-run with --rerun."* Saved answers mean finished
  tickets aren't charged again. Add one line to the deck noting the rerun.
- Once results are on screen, no code changes, including small ones.

## Finish and hand off
1. Paste: `Commit and push results/ with the message "Step 5 final test results".`

