# Stop the Bounce: Team Playbook for Claude Code

Claude Code writes and runs the code for this project. Each step below has its own file in `prompts/` with everything for that step in one place: how to start, what to paste, what a normal result looks like
Open the file for each step and work top to bottom.
Every number on the final deck traces back to a file in `results/`.

---

## 1. Getting started

Start with **prompts/00_setup.md**. It covers installing Claude Code,
saving the API key once, opening the project, and a free practice run.

Every later step starts with "pull the latest" and ends with "push and message the next person", so everyone always works from the same data and results.

---

## 2. What the code does (plain English)

```
fetch_bugzilla.py  ->  prepare_data.py  ->  run_systems.py  ->  evaluate.py
 download bugs        clean, scrub PII,     run 3 systems on      score vs. the bar,
 + change history     split 2025 / 2026     each ticket           write report
```

**The agent (`src/agent.py`) runs the 4 steps:**
1. Read the rule's pick (the bug's *first* component = what the keyword rule chose)
2. Retrieve the 8 most similar **2025** tickets and where they were finally fixed
3. Check team scopes (Bugzilla's official description of each component)
4. Claude decides: **confirm**, **reroute**, or **ask_for_details**, with a bounce-risk score, the missing info to request, and a one-line reason

**The three baselines it must beat (`src/baselines.py`):**
- *Keyword rules*: Power-Automate-style keyword lists learned from 2025 tickets
- *Text classifier*: logistic regression on the title + first comment, trained on 2025 tickets (no API calls; the standard simple model a data team would try first)
- *Plain AI model*: same Claude model, ticket text only (no past cases, no scopes, no rule pick)

**How each metric is computed (`src/evaluate.py`):**

| Metric | Definition | Bar |
|---|---|---|
| First-time-right | % of tickets whose team after review = final team | Higher than both baselines |
| Bounce recall | flagged bounces ÷ all bounces (flag = reroute or ask) | ≥ 40% |
| Bounce precision | real bounces ÷ all flags | ≥ 25% |
| Harm rate | correct rule picks the agent rerouted ÷ all correct picks | < 5% |
| Red team | % of vague tickets where it asked instead of guessing | Should ask |

It also reports 95% confidence intervals, results by segment (bugs that started in another product,
components new in 2026), staff-hours per 1,000 tickets, and whether the **stop rule** triggered.

---

## 3. Rules

1. **The test set is touched once.** `run_systems.py` refuses `--split test` without `--final` and locks after the first run. All tuning happens on 2025 dev data. 
2. **The bar never moves.** `BAR` in `config.py` 
3. **Log every tuning change** in `results/CHANGELOG.md`. It's our evidence of method.
4. **A strong baseline.** We tune the keyword rules as carefully as the agent (Prompt 02). 
5. **Report the cross-product segment separately.** Bugs that start in another product (e.g. Core) are easier to catch, so they could inflate our numbers.
6. **Hours saved are estimates.** They use Fini's vendor-reported 47 minutes. Say "estimated", never "saves".

---

## 4. Cost and time control

The kit uses **Claude Haiku 5.5** through Anthropic's API.
Anthropic's console bills the API separately from a Claude subscription; expect about $10–15 for the whole project. Keep a spend limit (e.g. $20) on the project's workspace.

| Step | Claude calls | Estimated cost |
|---|---|---|
| 2 Baselines | plain AI model on 1,000 tickets | ~$0.40 |
| 3 Agent tuning | agent on 1,000 tickets, ~10 prompt versions | ~$5 |
| 3.4 Fresh-sample and time checks | agent + plain on a second 1,000; agent on Oct–Dec 2025 | ~$1.40 |
| 4 Red team | 25 tickets | ~$0.05 |
| 5 Final test | agent + plain on 2,992 tickets | ~$2.70 |

- Always try `--mock` first (free and instant).
- Keyword rules and the text classifier never call Claude: tune them on all practice tickets for free.
- Every answer is saved in `data/llm_cache.jsonl`, so re-running the same tickets costs nothing and takes no time. 
- Whichever model you choose, use it for both the plain-AI baseline and the agent, and keep it the same from tuning to the final test.

