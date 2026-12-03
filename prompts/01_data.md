# Step 1 — Data and test set 

Goal: clean 2025 (build) and 2026 (final test) tables, plus a one-page check of our numbers against slide 2.

---

## Before you start
1. Open a terminal, go to the project folder (`cd ...`), type `claude`.
2. Get the latest version. Paste into Claude Code:
   `Pull the latest changes from our GitHub repo.` (Shared-drive teams: download the newest folder instead.)

## 1.1 Choose A or B

**A. The data was already downloaded.** First find out where the files are and what they look like
(CSV, Excel, JSON). Then paste, replacing the path:
```
We already downloaded Bugzilla data into <PATH TO OUR FILES>. Look at its columns (head and dtypes
only). Write a small script src/import_existing.py that converts it into the files prepare_data.py
expects (data/raw/bugs.jsonl, history.jsonl, first_comments.jsonl, components.json). If something
is missing (e.g. change history for the title at filing, or component descriptions), tell me exactly
what and fetch only the missing part with fetch_bugzilla.py functions.
```
Tip: drag the data file into the Claude Code window to paste its exact path.

**B. Download fresh.** Paste:
```
Run src/fetch_bugzilla.py. It is resumable; if it stops, run it again. Tell me progress every few minutes.
```
Expect about 30–60 minutes for ~8,000 bugs. Keep the laptop awake and plugged in. If Wi-Fi drops,
run the same prompt again and it continues where it stopped.

## 1.2 Build the tables and check them
Paste:
```
Run src/prepare_data.py and then check our proposal's claims. Our proposal (slide 2) says:
7,918 fixed Firefox bugs Jan 2025–Jun 2026, 56 final components, about 1 in 10 bounce,
4,717 in 2025 (dev) and 3,201 in 2026 H1 (test).
1. Make a table: proposal number vs. our number, before and after removing broad components.
   Explain any gap.
2. Check whether first comments were edited after filing: inspect the raw JSON keys of 5 first
   comments and tell me whether Bugzilla gives an edit marker. Report how many were edited.
3. Show 5 random DEV rows (title, first_comment first 200 chars, rule_pick, final_team) so I can
   eyeball that names and e-mails are removed.
4. What share of dev bounces started in another product (cross_product)? Those are easier to catch;
   we must report them separately.
5. How many test tickets belong to components that never appear in 2025? (counts only — do not open
   test rows).
Write the answers to results/DATA_CHECK.md.
```

## What a normal result looks like
- Total near **7,918**; dev near **4,717**; test near **3,201**. Small differences are fine. Removing
  "General"/"Untriaged" will lower the totals, which is expected; we report both numbers.
- Bounce rate around **8–15%** ("1 in 10").
- In the 5 sample rows you see `[email]`, `[user]` or `[name]` where people's details used to be.

## Worth a second look
- Bounce rate under 3% or over 30%: ask *"Why is the bounce rate so far from 1 in 10? Check how first component is calculated."*
- A real e-mail or full name still visible: ask *"Improve the scrub() function in prepare_data.py to remove this pattern, then re-run."*
- More than half of bounces are cross-product: note it. We'll present those separately so they don't inflate results.

## Finish and hand off
1. Open `results/DATA_CHECK.md` and read it. These numbers go on the final Data slide.
2. Paste: `Commit and push results/, data/processed/ and src/ to GitHub with the message "Step 1 data ready".`
   (Shared drive: upload the whole folder.)

