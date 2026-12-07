# Results — dev from20251001

| System | First-time-right | Bounce recall | Precision | Harm rate | Flagged |
|---|---|---|---|---|---|
| Rules only (today) | 90.4% | – | – | – | – |
| Keyword rules | 86.6% | 5.7% | 12.8% | 4.1% | 4.3% |
| Text classifier (logistic regression) | 88.2% | 7.5% | 21.6% | 2.9% | 3.4% |
| AI agent (ours) | 88.4% | 19.8% | 19.8% | 3.7% | 9.6% |

## 95% ranges (1101 tickets, 106 bounces)

| System | Bounce recall | Precision | Harm rate |
|---|---|---|---|
| Keyword rules | 1.8%–10.4% | 4.1%–22.0% | 3.0%–5.4% |
| Text classifier (logistic regression) | 2.8%–13.0% | 8.6%–36.4% | 2.0%–4.0% |
| AI agent (ours) | 12.4%–28.1% | 12.5%–28.2% | 2.7%–4.9% |

## Pre-set bar (slide 4)

- FAIL — Recall ≥ 40.0%
- FAIL — Precision ≥ 25.0%
- PASS — Harm < 5.0%
- PASS — Beats Keyword rules on first-time-right

95% bootstrap intervals — recall [0.124, 0.281], precision [0.125, 0.282], harm [0.027, 0.049]

## Workflow estimate (not a measured productivity result)

- Per 1,000 tickets: 19 bounces caught, 96 flags to review -> about 10 staff-hours saved (at 47 min per bounce, 3 min per flag review).
- Break-even: reviewing a flag may take up to 9 minutes before the agent stops paying off.
- Stop rule: not triggered

## Agent by segment

| Segment | Tickets | Bounces | Recall | Precision | Harm | Asked for details |
|---|---|---|---|---|---|---|
| Within Firefox | 1083 | 88 | 20.5% | 17.5% | 3.7% | 4.5% |
| Started in another product | 18 | 18 | 16.7% | 100.0% | 0.0% | 0.0% |
| Title only (no description) | 122 | 3 | 66.7% | 6.1% | 9.2% | 17.2% |
| Title + description | 979 | 103 | 18.4% | 26.0% | 3.0% | 2.9% |

## Risk-threshold sweep (DEV ONLY — pick one, set RISK_THRESHOLD, then freeze)

| Threshold | Recall | Precision | Harm |
|---|---|---|---|
| 0 | 19.8% | 19.8% | 3.7% |
| 0.3 | 17.9% | 18.3% | 3.7% |
| 0.4 | 17.9% | 19.2% | 3.2% |
| 0.5 | 15.1% | 20.0% | 1.8% |
| 0.6 | 13.2% | 20.6% | 1.2% |
| 0.7 | 10.4% | 33.3% | 0.7% |
| 0.8 | 6.6% | 31.8% | 0.4% |
| 0.9 | 0.0% | 0.0% | 0.0% |
