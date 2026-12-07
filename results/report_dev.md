# Results — dev

| System | First-time-right | Bounce recall | Precision | Harm rate | Flagged |
|---|---|---|---|---|---|
| Rules only (today) | 94.3% | – | – | – | – |
| Keyword rules | 90.8% | 24.6% | 23.0% | 5.0% | 6.1% |
| Text classifier (logistic regression) | 95.2% | 35.1% | 66.7% | 1.1% | 3.0% |
| Plain AI model | 64.5% | 84.2% | 12.5% | 35.6% | 38.4% |

## 95% ranges (1000 tickets, 57 bounces)

| System | Bounce recall | Precision | Harm rate |
|---|---|---|---|
| Keyword rules | 13.6%–37.5% | 12.5%–33.8% | 3.7%–6.4% |
| Text classifier (logistic regression) | 22.4%–49.0% | 48.4%–83.3% | 0.4%–1.8% |
| Plain AI model | 73.9%–93.9% | 9.6%–16.0% | 32.7%–38.8% |
