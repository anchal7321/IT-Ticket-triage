# Tuning changelog (dev split only)

| Date | Who | Change | Dev recall | Dev precision | Dev harm | Kept? |
|---|---|---|---|---|---|---|
| | | Baseline run, no changes | | | | — |
| 2026-12-03 | Anchal | Added text-classifier baseline (logistic regression on title + first comment, out-of-fold on dev), per professor feedback. Starting min_conf = 0.5, to tune in Step 2 | | | | Yes |
| 2026-12-05 | Anchal | Method: tune on 1,000 dev tickets (not 300); free baselines tuned on all dev; 95% ranges shown for every system; before freezing, one fresh-sample check (--seed 7 --tag fresh) and one time check (--holdout-from 2025-10-01). No model or prompt change | | | | Yes |
| 2026-12-06 | Anchal | Report only: "Title only (no description)" and "Title + description" rows plus an "Asked for details" column in the agent's segment table (Zoe's suggestion). No model or prompt change | | | | Yes |
