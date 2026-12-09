# Results — test

| System | First-time-right | Bounce recall | Precision | Harm rate | Flagged |
|---|---|---|---|---|---|
| Rules only (today) | 96.6% | – | – | – | – |
| Keyword rules | 93.1% | 6.8% | 6.2% | 3.6% | 3.7% |
| Text classifier (logistic regression) | 93.1% | 13.6% | 11.0% | 3.9% | 4.2% |
| Plain AI model | 69.7% | 74.8% | 8.3% | 29.6% | 31.2% |
| AI agent (ours) | 94.3% | 33.0% | 12.1% | 3.1% | 9.4% |

## 95% ranges (2992 tickets, 103 bounces)

| System | Bounce recall | Precision | Harm rate |
|---|---|---|---|
| Keyword rules | 2.2%–11.9% | 2.0%–10.9% | 3.0%–4.3% |
| Text classifier (logistic regression) | 7.4%–20.8% | 5.9%–16.9% | 3.2%–4.6% |
| Plain AI model | 66.1%–83.3% | 6.4%–10.1% | 28.0%–31.3% |
| AI agent (ours) | 23.3%–42.6% | 8.2%–16.2% | 2.5%–3.7% |

## Pre-set bar (slide 4)

- FAIL — Recall ≥ 40.0%
- FAIL — Precision ≥ 25.0%
- PASS — Harm < 5.0%
- PASS — Beats Keyword rules on first-time-right
- PASS — Beats Plain AI model on first-time-right

95% bootstrap intervals — recall [0.233, 0.426], precision [0.082, 0.162], harm [0.025, 0.037]

## Workflow estimate (not a measured productivity result)

- Per 1,000 tickets: 11 bounces caught, 94 flags to review -> about 4 staff-hours saved (at 47 min per bounce, 3 min per flag review).
- Break-even: reviewing a flag may take up to 6 minutes before the agent stops paying off.
- Stop rule: not triggered

## Agent by segment

| Segment | Tickets | Bounces | Recall | Precision | Harm | Asked for details |
|---|---|---|---|---|---|---|
| Within Firefox | 2963 | 74 | 31.1% | 8.5% | 3.1% | 5.5% |
| Started in another product | 29 | 29 | 37.9% | 100.0% | 0.0% | 10.3% |
| Components new in 2026 | 162 | 4 | 50.0% | 4.2% | 5.1% | 24.1% |
| Components seen in 2025 | 2830 | 99 | 32.3% | 13.7% | 3.0% | 4.5% |
| Title only (no description) | 341 | 3 | 100.0% | 4.5% | 2.1% | 16.7% |
| Title + description | 2651 | 100 | 31.0% | 14.4% | 3.2% | 4.1% |
