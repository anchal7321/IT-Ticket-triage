# Step 2 — Baselines 

Goal: two fair opponents for our agent. One is keyword rules like Power Automate; the other is a plain Claude model with no past cases.

Why it matters: a strong baseline makes the result believable. 

---

## Before you start
1. Terminal → project folder → `claude`.
2. Paste: `Pull the latest changes from GitHub and confirm data/processed/dev.csv exists.`
   If dev.csv is missing, Step 1 isn't pushed yet; check with team member who handled the data

## 2.1 Run both baselines on 300 practice tickets
Paste:
```
Run: python src/run_systems.py --split dev --sample 300 --systems keyword,plain
then: python src/evaluate.py --split dev
Explain the table in plain English.
```
This makes about 300 Claude calls and takes a few minutes. Answers are saved, so re-running costs nothing.

## 2.2 Make the keyword rules realistic
Paste:
```
1. Show the 15 keywords learned for the 5 largest teams. Do they look like what a Power Automate
   rule-writer would choose? If clearly silly (stop-words, numbers), suggest fixes to STOP in baselines.py.
2. Try min_score in KeywordRules at 2, 3, 4 and 5 on dev. Pick the value with the best
   first-time-right and harm under 5%, so our keyword baseline is a FAIR, strong opponent, not a
   straw man. Record the choice in results/CHANGELOG.md.
```

## 2.3 Understand the plain AI model's mistakes
Paste:
```
For the plain AI model, show 3 tickets it rerouted wrongly and explain in one line each why
(it has no past cases or scopes). Save them to results/baseline_examples.md for the deck.
```

## What a normal result looks like
- *Rules only (today)* first-time-right is about 85–92% (100% minus the bounce rate).
- *Keyword rules* changes only a small share of tickets (under ~15% flagged).
- *Plain AI model* often flags many tickets and has a high harm rate. That's expected and is the
  reason we need past cases and scopes. It becomes a useful slide.

## Worth a second look
- Keyword rules flag 0% of tickets: ask *"Why does the keyword baseline never reroute? Lower min_score and show me."*
- The plain model errors on every ticket: ask *"Check the API key and the model name in config.py."*

## Finish and hand off
1. Check that `results/CHANGELOG.md` has a row for the chosen `min_score`.
2. Paste: `Commit and push src/ and results/ with the message "Step 2 baselines set".`
3. *"Baselines done. Ready for Step 3."*
