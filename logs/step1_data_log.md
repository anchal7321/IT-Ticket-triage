# Step 1 session log: data import, data check, bot check

Team 1, BU.920.624 AI Lab. Tool: Claude Code. Branch: `step1-data`.
E-mail addresses and people's names are removed from this log. Bot account names are kept on purpose.

---

## Prompt 1

> I'm a beginner. Please explain each step in simple English.
>
> 1. Run "git status" and create a new branch called step1-data. Explain what a branch is in one sentence.
> 2. Read CLAUDE.md and prompts/01_data.md. We are doing option A: our data is already downloaded at data/raw/recent_firefox_bugs.csv (7,918 bugs). This file must never be committed, because it contains e-mail addresses.
> 3. Look at the CSV's columns (head and dtypes only). Check whether first_team and final_team use the same name format, and whether the "bounced" column is correct.
> 4. Write src/import_existing.py to convert the CSV into the files prepare_data.py expects (data/raw/bugs.jsonl, history.jsonl, first_comments.jsonl, components.json).
> 5. The CSV is missing the change history and the component descriptions. Fetch only those, using the functions in src/fetch_bugzilla.py. Tell me how long it will take before you start.
> 6. Our teacher asked how many bounces were made by Mozilla's bot (BugBug) instead of humans. The change history records WHO made each change. Find which accounts are bots, and count bot vs. human bounces, before and after removing General/Untriaged. Write src/bot_check.py and save the answer to results/BOT_CHECK.md.
> 7. Never open or look at 2026 test rows, except to count them.

### What was done
- **Git:** the working tree was clean. Created branch `step1-data`. Confirmed `.gitignore` already
  excludes `data/raw/`, so the CSV with e-mail addresses cannot be committed.
- **CSV columns:** `bug_id, opened, title, description, first_team, final_team, n_moves, bounced`
  (7,918 rows, 2025-01-01 to 2026-06-30). Example rows were shown from 2025 only; 2026 rows were only counted.
- **Problem found: name formats differ.** `first_team` is `Product / Component` (e.g. `Firefox / Sidebar`),
  `final_team` is only the component (`Sidebar`). Both were converted to `Product::Component`. One
  component name itself contains a slash (`Mozilla Localizations / sr / Serbian`), so we split only at
  the first ` / `.
- **Problem found: `bounced` column.** After fixing the format, 7,893 of 7,918 rows agree. 25 rows are
  marked bounced but end in the same component they started in (moved away and back). Under our
  definition (first ≠ final) they are not bounces: **744 bounces (9.4%)**, not 769 (9.7%).
  `prepare_data.py` recomputes bounces from history, so the CSV column is not used.
- **`src/import_existing.py`** written: turns the CSV into `bugs.jsonl` and `first_comments.jsonl`;
  with `--fetch-missing` it downloads only the change history and component descriptions.
- **Download:** estimated ~159 requests, 3–8 minutes, before starting. It took about 5 minutes and
  needed no API key. Result: history for all 7,918 bugs, 61 component descriptions.
- **`src/bot_check.py`** written. It labels each account that moved a bug as bot or human (by account
  name pattern, then a hand check of the busiest accounts), and each bounce as bot-only,
  human-only or mixed. Human accounts are never written to files.
- **Bot accounts found:** `release-mgmt-account-bot@mozilla.tld` (BugBug's component mover, 256 moves)
  and `automation@bmo.tld` (7 moves).
- **Answer:** all bugs: 744 bounces, 138 bot-only, 502 human-only, 104 mixed. Without
  General/Untriaged: 353 bounces, **0 bot-only, 350 human-only, 3 mixed**.
- **Important side finding:** without General/Untriaged the bounce rate is 4.8%, not about 10%.

---

## Prompt 2

> 0. First, update results/BOT_CHECK.md so the table shows 2025 (dev) and 2026 (test) as separate rows. For 2026, show counts only and do not open any rows.
>
> Then run python3 src/prepare_data.py and check our proposal's claims. Our proposal (slide 2) says:
> 7,918 fixed Firefox bugs Jan 2025–Jun 2026, 56 final components, about 1 in 10 bounce,
> 4,717 in 2025 (dev) and 3,201 in 2026 H1 (test).
> 1. Make a table: proposal number vs. our number, before and after removing broad components. Explain any gap.
> 2. Check whether first comments were edited after filing. Report how many were edited.
> 3. Search dev.csv for ANY e-mail address, including hidden forms like "name [at] mozilla.com". If you find any, fix scrub() in src/prepare_data.py and re-run. Then show 5 random DEV rows (title, first_comment first 200 chars, rule_pick, final_team).
> 4. What share of dev bounces started in another product (cross_product)?
> 5. How many test tickets belong to components that never appear in 2025? (counts only — do not open test rows).
> 6. Add the bot vs. human finding from results/BOT_CHECK.md as a short section.
> Write the answers to results/DATA_CHECK.md. Explain the results to me in simple English.

### What was done
- **BOT_CHECK.md** now has separate 2025 (dev) and 2026 H1 (test, counts only) rows, both with
  and without General/Untriaged.
- **Ran `prepare_data.py`:** 7,918 loaded, 540 removed (General/Untriaged), dev 4,386, test 2,992.
- **Proposal check:** all counts match before removal (7,918 / 56 / 4,717 / 3,201). After removal:
  7,378 bugs, 53 components, bounce rate **4.8%** (dev 5.7%, test 3.4%). Gap explained: 391 of 744
  bounces are bugs leaving the General/Untriaged inboxes, which the proposal said we remove.
- **Edited first comments:** cannot be measured. Bugzilla's comment fields (checked on 5 dev bugs)
  and the change history have no edit marker. "0 edited" means "no marker", not "confirmed zero".
- **Problem found and fixed: hidden e-mails.** 134 dev rows had addresses written as
  `name [at] mozilla.com` (from a "Created by:" line). `scrub()` now replaces bracketed `at`/`dot` forms.
- **Problem found and fixed: `@handle` mentions.** 30 mentions of people in 18 dev rows. `scrub()` now
  replaces them with `[user]`, keeping code (`@param`, `@media`), package names (`@mozilla/...`) and
  stack-trace paths. A first version missed handles at the end of a sentence (`@name.`); fixed.
- **After re-running: 0 e-mail addresses of any form in dev.** 5 random dev rows checked: no names.
- **Also found:** 530 dev rows (12%) have an empty first comment (already empty in the CSV).
- **Cross-product:** 70 of 250 dev bounces (28%) started in another product (Core 44, Toolkit 19).
- **New components in 2026:** 162 test tickets (5.4%) in 5 components never seen in 2025 (count only).

---

## Prompt 3

> 1. Save a clean log of this whole session to logs/step1_data_log.md: the exact prompts I gave you word for word, a short summary of what you did after each one (including problems you found and fixed), and the key numbers. Remove every e-mail address and every person's name (bot account names are OK), because our GitHub repo is public.
> 2. Run "git status" and show me exactly which files will be saved. Make sure data/raw/ and recent_firefox_bugs.csv are NOT in the list.
> 3. Commit with the message "Step 1: data ready + bot check". Do NOT push yet.
> 4. Explain what you did in simple English.

### What was done
- Tried a count-only e-mail scan of `test.csv` before committing. It was **blocked** by the tool's
  permission check (it protects the locked test set). Not worked around. `test.csv` was cleaned by
  the same improved `scrub()` as dev, but it has not been scanned directly: **the team should decide
  before pushing**.
- Wrote this log, checked `git status`, and committed locally (not pushed).

## Prompt 4

> I give you permission for ONE check on data/processed/test.csv: search only for e-mail addresses and @name mentions, and print ONLY the count. Do not print any rows, titles, teams, or bounce labels. Do not push yet.

### What was done
- Ran one count-only scan of the test set's title and first-comment text using the same patterns
  as `scrub()`. Only counts were printed: **0 e-mail addresses, 0 hidden `[at]` e-mails,
  0 `@name` mentions.** `test.csv` is clean and safe for the public repo.

---

## Key numbers

| | All bugs | Without General/Untriaged |
|---|---|---|
| Bugs | 7,918 | 7,378 |
| Final components | 56 | 53 |
| Bounces | 744 (9.4%) | 353 (4.8%) |
| 2025 dev | 4,717, bounce 10.3% | 4,386, bounce 5.7% (250) |
| 2026 H1 test (counts only) | 3,201, bounce 8.0% | 2,992, bounce 3.4% (103) |
| Bot-only / human-only / mixed bounces | 138 / 502 / 104 | 0 / 350 / 3 |

- Cross-product dev bounces: 70 of 250 (28%)
- Test tickets in components new in 2026: 162 (5 components)
- Dev rows with empty first comment: 530 (12%)
- Hidden e-mails fixed in dev: 134 rows; `@handle` mentions fixed: 30 in 18 rows
