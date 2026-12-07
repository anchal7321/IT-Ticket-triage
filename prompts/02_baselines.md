# Step 2 — Baselines 

Goal: three fair opponents for our agent:
- **Keyword rules**, like Power Automate.
- **Text classifier** (logistic regression on the title + first comment). Our professor asked for this: it is the simple model a real data team would try first. Free, no API calls.
- **Plain AI model**: Claude with no past cases.

Why it matters: a strong baseline makes the result believable. 

---

## Before you start
1. Terminal → project folder → `claude`.
2. Paste: `Pull the latest changes from GitHub and confirm data/processed/dev.csv exists.`
   If dev.csv is missing, Step 1 isn't pushed yet; check with team member who handled the data

## 2.1 Run all three baselines on 1,000 practice tickets
Paste:
```
Run: python src/run_systems.py --split dev --sample 1000 --systems keyword,logreg,plain
then: python src/evaluate.py --split dev
Explain the table in plain English, including the "95% ranges" table under it.
```
This makes about 1,000 Claude calls (only the plain AI model uses Claude; about $0.40) and takes a few minutes. Answers are saved, so re-running costs nothing.

Why 1,000 and not 300: only about 1 in 18 practice tickets bounces, so 300 tickets hold only ~17 bounces and the scores jump around by luck. 1,000 holds ~57.

**Tune the free baselines on all 4,386 practice tickets.** Keyword rules and the text classifier make no Claude calls, so when you try their settings in 2.2 and 2.2b, run them on the whole practice set (steadier numbers, no cost) and keep the results apart from the 1,000-ticket table:
```
python src/run_systems.py --split dev --systems keyword,logreg --tag full
python src/evaluate.py --split dev --tag full
```

**Reading the 95% ranges:** they show how far a score could move by luck. Only call a setting "better" if its range barely overlaps the old one; a gain of one or two tickets is noise.

## 2.2 Make the keyword rules realistic
Paste:
```
1. Show the 15 keywords learned for the 5 largest teams. Do they look like what a Power Automate
   rule-writer would choose? If clearly silly (stop-words, numbers), suggest fixes to STOP in baselines.py.
2. Try min_score in KeywordRules from 3 to 10 on all dev tickets, scored out-of-fold (--tag full, free).
   Pick the value with the tuning rule below, so our keyword baseline is a FAIR, strong opponent,
   not a straw man. Record the choice in results/CHANGELOG.md.
```

**The tuning rule (same for every opponent).** Use the out-of-fold (fair) numbers on all dev tickets, and only settings with harm under 5%. Then:
1. **If some settings beat "Rules only (today)" on first-time-right** (they fix more than they break), pick the one with the best first-time-right. If two are within noise (a few tickets apart), pick the one that sends more bounces to the right team.
2. **If no setting beats "Rules only (today)"** (every setting breaks more than it fixes), "best first-time-right" just means "move almost nothing". Then pick the setting that catches the most bounces.

What the rule picked (finalised after seeing the Step 2 results, disclosed in the CHANGELOG):
- **Keyword rules → min_score = 8** (case 2: no setting beats rules only; 8 catches the most bounces with out-of-fold harm under 5%).
- **Text classifier → min_conf = 0.6** (case 1: 0.6 and 0.7 beat rules only and are within one ticket of each other; 0.6 sends more bounces to the right team).

## 2.2b Tune the text classifier just as fairly
Paste:
```
The text classifier (TextClassifier in baselines.py) reroutes only when it is at least min_conf
sure another team is right. Dev tickets are scored out-of-fold, so it never grades itself on a
ticket it trained on.
1. Try min_conf at 0.3, 0.4, 0.5, 0.6 and 0.7 on all dev tickets (--systems logreg --tag full; it is free).
   Pick the value with the same tuning rule as the keyword baseline (see 2.2). Set it as the
   default in TextClassifier and record it in results/CHANGELOG.md.
2. Show its first-time-right next to the keyword rules. Which simple baseline is stronger?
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
- *Text classifier* usually beats the keyword rules. It is the toughest simple opponent, so beating it is the headline result.
- *Plain AI model* often flags many tickets and has a high harm rate. That's expected and is the
  reason we need past cases and scopes. It becomes a useful slide.

## Worth a second look
- Keyword rules flag 0% of tickets: ask *"Why does the keyword baseline never reroute? Lower min_score and show me."*
- The plain model errors on every ticket: ask *"Check the API key and the model name in config.py."*

## Finish and hand off
1. Check that `results/CHANGELOG.md` has rows for the chosen `min_score` and `min_conf`.
2. Paste: `Commit and push src/ and results/ with the message "Step 2 baselines set".`
3. *"Baselines done. Ready for Step 3."*
