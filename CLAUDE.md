# Stop the Bounce: AI Ticket Triage (BU.920.624 AI Lab, Team 1)

Claude Code reads this file automatically. These are the rules for helping this team.

## What we are building
An AI agent that reviews the team a keyword rule picked for a new ticket, catches misroutes,
and confirms, reroutes, or asks for details BEFORE the ticket bounces. Data: fixed Firefox bugs
from Mozilla Bugzilla (Jan 2025 – Jun 2026). The first product/component is the "rule's pick",
the final component is the right answer, and a change between them is a "bounce".

## Pipeline (run from `src/`)
1. `python fetch_bugzilla.py` downloads raw data to `data/raw/` (resumable)
2. `python prepare_data.py` writes `data/processed/dev.csv`, `test.csv`, `scopes.json`
3. `python run_systems.py --split dev --sample 300` runs keyword rules, the plain AI model and the agent
4. `python evaluate.py --split dev` writes `results/report_dev.md`
Use `--mock` to test the pipeline with no API calls.

## Hard rules 
- **Never read, print, sample, or summarize `data/processed/test.csv` or any `results/test_*` file**
  except during the single final run (`run_systems.py --split test --final`), and only when a team
  member explicitly says "final test run".
- All prompt and threshold tuning uses the **dev** split only. Log every change to the agent prompt,
  TOP_K, model or RISK_THRESHOLD in `results/CHANGELOG.md` (date, what changed, dev metrics before/after).
- **Never edit `BAR` in `config.py`.** The bar was set in the proposal before we saw results.
- The agent sees only the title at filing and the first comment, never later comments or the final
  component. Retrieval indexes the dev set only.
- Keep names and e-mail addresses out of anything shown in the deck (the data is scrubbed; keep it so).
- Report results honestly, including failures. If a bar is missed, say so and explain why.
- Workflow-hours numbers are **estimates** based on Fini's vendor-reported 47 minutes, not measured savings.

## How to help
-  Explain what you are about to run in one plain
  sentence, run it, then summarize the result in plain English with the key numbers.
- Prefer small, readable changes to the existing scripts over new frameworks.
- When an API run is large (more than 500 tickets), say roughly how many calls it will make first.
- `ANTHROPIC_API_KEY` must be set in the shell for non-mock runs. Never write the key into a file.
