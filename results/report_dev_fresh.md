# Results — dev fresh

| System | First-time-right | Bounce recall | Precision | Harm rate | Flagged |
|---|---|---|---|---|---|
| Rules only (today) | 94.3% | – | – | – | – |
| Keyword rules | 90.2% | 26.3% | 22.4% | 5.5% | 6.7% |
| Text classifier (logistic regression) | 94.4% | 31.6% | 54.5% | 1.6% | 3.3% |
| AI agent (ours) | 94.6% | 45.6% | 34.2% | 2.1% | 7.6% |

## 95% ranges (1000 tickets, 57 bounces)

| System | Bounce recall | Precision | Harm rate |
|---|---|---|---|
| Keyword rules | 15.6%–37.5% | 12.9%–32.8% | 4.2%–7.0% |
| Text classifier (logistic regression) | 19.7%–43.1% | 38.5%–70.0% | 0.8%–2.5% |
| AI agent (ours) | 32.7%–58.2% | 24.0%–44.6% | 1.3%–3.1% |

## Pre-set bar (slide 4)

- PASS — Recall ≥ 40.0%
- PASS — Precision ≥ 25.0%
- PASS — Harm < 5.0%
- PASS — Beats Keyword rules on first-time-right

95% bootstrap intervals — recall [0.327, 0.582], precision [0.24, 0.446], harm [0.013, 0.031]

## Workflow estimate (not a measured productivity result)

- Per 1,000 tickets: 26 bounces caught, 76 flags to review -> about 17 staff-hours saved (at 47 min per bounce, 3 min per flag review).
- Break-even: reviewing a flag may take up to 16 minutes before the agent stops paying off.
- Stop rule: not triggered

## Agent by segment

| Segment | Tickets | Bounces | Recall | Precision | Harm | Asked for details |
|---|---|---|---|---|---|---|
| Within Firefox | 980 | 37 | 51.4% | 27.5% | 2.1% | 3.1% |
| Started in another product | 20 | 20 | 35.0% | 100.0% | 0.0% | 5.0% |
| Title only (no description) | 127 | 4 | 25.0% | 6.2% | 1.6% | 10.2% |
| Title + description | 873 | 53 | 47.2% | 41.7% | 2.2% | 2.1% |

## Risk-threshold sweep (DEV ONLY — pick one, set RISK_THRESHOLD, then freeze)

| Threshold | Recall | Precision | Harm |
|---|---|---|---|
| 0 | 45.6% | 34.2% | 2.1% |
| 0.3 | 36.8% | 30.4% | 1.9% |
| 0.4 | 33.3% | 29.2% | 1.7% |
| 0.5 | 33.3% | 32.2% | 1.2% |
| 0.6 | 33.3% | 36.5% | 0.8% |
| 0.7 | 31.6% | 50.0% | 0.6% |
| 0.8 | 24.6% | 63.6% | 0.3% |
| 0.9 | 7.0% | 44.4% | 0.3% |
