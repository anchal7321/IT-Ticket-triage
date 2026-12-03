# Tuning changelog (dev split only)

| Date | Who | Change | Dev recall | Dev precision | Dev harm | Kept? |
|---|---|---|---|---|---|---|
| | | Baseline run, no changes | | | | — |
| 2026-12-03 | Anchal | Added text-classifier baseline (logistic regression on title + first comment, out-of-fold on dev), per professor feedback. Starting min_conf = 0.5, to tune in Step 2 | | | | Yes |
