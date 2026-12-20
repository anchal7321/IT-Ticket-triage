# pass@3 and pass^3: frozen agent on the 40 red-team tickets

Frozen Round 4 agent (claude-haiku-5-5, claude-sonnet-5-5 as second opinion, no changes), run 3 times on `redteam/redteam_tickets.csv`. The 2026 test set was not used. The LLM cache was bypassed (fresh API calls every run) and `data/llm_cache.jsonl` was not read or changed.

**Correct** = the action matches `expected_action`, and for clear tickets (confirm or reroute) the team also matches `expected_team`. Vague tickets have no expected team in the file, so only the action is checked (the same rule `evaluate.py` uses for the red team).

## Results

| Measure | Tickets | Share |
|---|---:|---:|
| Run 1 | 31 of 40 | 77.5% |
| Run 2 | 31 of 40 | 77.5% |
| Run 3 | 31 of 40 | 77.5% |
| **pass@3** (correct in at least 1 of 3 runs) | 31 of 40 | **77.5%** |
| **pass^3** (correct in all 3 runs) | 31 of 40 | **77.5%** |

## By ticket type

| Type | pass@3 | pass^3 |
|---|---:|---:|
| Vague (should ask for details) | 25 of 25 | 25 of 25 |
| Clear (confirm or reroute) | 6 of 15 | 6 of 15 |

Tickets whose result changed between runs: none.

For reference, the original Step 4 run (cached, 2026-12-08) scored 30 of 40 on the same rule (24 of 25 vague, 6 of 15 clear).

Per-run decisions: `results/passk_redteam_runs.csv`. Script: `src/passk_redteam.py`.

Note on rt27 ("It keeps asking me to sign in", written by ChatGPT): in the original Step 4 run the agent confirmed the
rule's pick instead of asking. In all 3 fresh runs it asked for details. Counting the original run as well
(4 runs), 30 of 40 tickets were correct in every run (75.0%).
