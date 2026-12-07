# Results — dev

| System | First-time-right | Bounce recall | Precision | Harm rate | Flagged |
|---|---|---|---|---|---|
| Rules only (today) | 94.3% | – | – | – | – |
| Keyword rules | 90.8% | 24.6% | 23.0% | 5.0% | 6.1% |
| Text classifier (logistic regression) | 95.2% | 35.1% | 66.7% | 1.1% | 3.0% |
| Plain AI model | 64.5% | 84.2% | 12.5% | 35.6% | 38.4% |
| AI agent (ours) | 95.2% | 45.6% | 36.6% | 1.7% | 7.1% |

## 95% ranges (1000 tickets, 57 bounces)

| System | Bounce recall | Precision | Harm rate |
|---|---|---|---|
| Keyword rules | 13.6%–37.5% | 12.5%–33.8% | 3.7%–6.4% |
| Text classifier (logistic regression) | 22.4%–49.0% | 48.4%–83.3% | 0.4%–1.8% |
| Plain AI model | 73.9%–93.9% | 9.6%–16.0% | 32.7%–38.8% |
| AI agent (ours) | 32.5%–59.6% | 25.4%–47.9% | 0.9%–2.6% |

## Pre-set bar (slide 4)

- PASS — Recall ≥ 40.0%
- PASS — Precision ≥ 25.0%
- PASS — Harm < 5.0%
- PASS — Beats Keyword rules on first-time-right
- PASS — Beats Plain AI model on first-time-right

95% bootstrap intervals — recall [0.325, 0.596], precision [0.254, 0.479], harm [0.009, 0.026]

## Workflow estimate (not a measured productivity result)

- Per 1,000 tickets: 26 bounces caught, 71 flags to review -> about 17 staff-hours saved (at 47 min per bounce, 3 min per flag review).
- Break-even: reviewing a flag may take up to 17 minutes before the agent stops paying off.
- Stop rule: not triggered

## Agent by segment

| Segment | Tickets | Bounces | Recall | Precision | Harm | Asked for details |
|---|---|---|---|---|---|---|
| Within Firefox | 978 | 35 | 51.4% | 28.6% | 1.7% | 3.0% |
| Started in another product | 22 | 22 | 36.4% | 100.0% | 0.0% | 0.0% |
| Title only (no description) | 130 | 5 | 20.0% | 5.9% | 4.0% | 8.5% |
| Title + description | 870 | 52 | 48.1% | 46.3% | 1.3% | 2.1% |

## Risk-threshold sweep (DEV ONLY — pick one, set RISK_THRESHOLD, then freeze)

| Threshold | Recall | Precision | Harm |
|---|---|---|---|
| 0 | 45.6% | 36.6% | 1.7% |
| 0.3 | 29.8% | 27.9% | 1.6% |
| 0.4 | 26.3% | 25.9% | 1.5% |
| 0.5 | 24.6% | 28.0% | 1.0% |
| 0.6 | 24.6% | 31.8% | 0.6% |
| 0.7 | 24.6% | 56.0% | 0.2% |
| 0.8 | 22.8% | 68.4% | 0.2% |
| 0.9 | 7.0% | 100.0% | 0.0% |
