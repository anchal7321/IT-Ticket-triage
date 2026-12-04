# Data check (Step 1): our numbers vs. the proposal

Source: our existing CSV download (7,918 fixed Firefox bugs), converted with `src/import_existing.py`,
plus the Bugzilla change history and component descriptions fetched with `fetch_bugzilla.py` functions.
Tables built with `src/prepare_data.py`. 2026 test rows were **counted only, never opened**.

## 1. Proposal (slide 2) vs. our numbers

| Claim | Proposal | Ours, all bugs | Ours, without General/Untriaged |
|---|---|---|---|
| Fixed Firefox bugs, Jan 2025 – Jun 2026 | 7,918 | **7,918** | 7,378 (540 removed) |
| Final components | 56 | **56** | 53 |
| Bounce rate | "about 1 in 10" | **9.4%** (744) | **4.8%** (353) |
| 2025 = dev | 4,717 | **4,717** (bounce 10.3%) | 4,386 (bounce **5.7%**, 250 bounces, 48 components) |
| 2026 H1 = test | 3,201 | **3,201** (bounce 8.0%) | 2,992 (bounce **3.4%**, 103 bounces, 49 components) |

**The counts match the proposal exactly before we remove the broad components.** The gaps:

- **9.4% vs. the CSV's own 9.7%.** The CSV marks 25 bugs as bounced although they ended in the
  same component they started in (moved away and back again). Our rule (first ≠ final, from the
  change history) does not count those. 744 bounces, cross-checked two ways.
- **56 → 53 components.** Removing General and Untriaged takes away 2; one more small component
  disappears because all its bugs started or ended in General/Untriaged.
- **"1 in 10" only holds with General/Untriaged included.** About half of all bounces (391 of 744)
  are bugs leaving those two inboxes. That is normal triage, not a misroute, and the proposal said we
  would remove them. **Without them, the real misroute rate is 1 in 21 (4.8%)**: 1 in 18 in 2025 and
  1 in 29 in 2026 H1. This is below the 8–15% the step guide expected, and the deck must say so.
  Consequence: fewer positives to catch (250 in dev, 103 in test), so precision will be harder to
  reach (a 3.4% base rate means most flags will be wrong unless the agent is very selective).

## 2. Were first comments edited after filing?

**We cannot tell, so we report it as unknown, not as zero.** `prepare_data.py` reports 0 edited, but only
because no edit marker exists:
- The raw Bugzilla comment object (checked on 5 dev bugs) has these keys: `attachment_id, author,
  bug_id, collapsed, count, creation_time, creator, id, is_private, raw_text, reactions, tags, text, time`.
  None of them marks an edit.
- The change history (about 210,000 field changes) has no comment-edit record; the only
  comment-related field is `comment_tag`.
- Our CSV's `description` column has no edit information either.

Risk: low but not zero. Bugzilla comment editing is restricted, so edits to comment 0 should be rare.

## 3. Privacy: e-mail and name scan of dev.csv

We searched every dev title and first comment for plain addresses, `mailto:`, `name [at] domain`,
`(at)`/`{at}`/`<at>`, `name at domain dot com`, and `@handle` mentions.

**Found and fixed:**
- **134 dev rows** still had addresses written as `name [at] mozilla.com`, all from a
  `**Created by:** ...` line in synced tickets. `scrub()` now also replaces bracketed `at`/`dot`
  forms with `[email]`.
- **30 `@handle` mentions in 18 dev rows** (for example "@name, can you check"). `scrub()` now
  replaces these with `[user]`, but keeps code such as `@param` and `@media`, package names such as
  `@mozilla/...`, and stack-trace or `@mozilla.org/...` paths.

**After re-running: 0 e-mail addresses of any form in dev.** The remaining `@` signs are code
(stack traces, `@@` diff lines, `@mozilla.org/...` IDs, `@param`).

Also noticed: **530 dev rows (12%) have an empty first comment.** It was already empty in the CSV, so
for these bugs the agent only sees the title. 20 of the 250 dev bounces are among them.

### 5 random dev rows (seed 42)

| id | title | first_comment (first 200 chars) | rule_pick | final_team |
|---|---|---|---|---|
| 1983918 | Users should have the ability to trigger a backup manually through a button | In about:preferences, under backup, users should be able to trigger a backup manually when they want to through a button of sorts. | Firefox::Profile Backup | Firefox::Profile Backup |
| 1987645 | [Experiment] The "fxms-message-2 does not validate" error is displayed when trying to enroll in the "firefox-vpn-for-windows-10-users" experiment | \*\*[Affected versions]:\*\* - Firefox RC 143.0 - Build ID: 20250908174027 \*\*[Affected Platforms]:\*\* - Windows 10 x64 \*\*[Prerequisites]:\*\* - Have a Firefox en-US locale installed. - Have a Firefox profi | Firefox::IP Protection | Firefox::IP Protection |
| 1982024 | The market Opt In section is not correctly rendered when the browser is resized to the minimum width | Created attachment 9506020 Resize browser section.jpg \*\*[Affected versions]:\*\* - Firefox Nightly 143.0a1 (Build ID: 20250807210829) \*\*[Affected Platforms]:\*\* - Windows 11 x64 - Ubuntu 24.04 x64 - ma | Firefox::Address Bar | Firefox::Address Bar |
| 1955537 | Use appShutdownConfirmed instead of quitApplicationGranted in FxAccountsCommands | *(empty)* | Core::DOM: Content Processes | Firefox::Sync |
| 1955030 | Sidebar closes automatically when the Sidebar button is pinned to Overflow menu | Created attachment 9473030 pin_overflow.gif \*\*Found in\*\* - Firefox 138.0a1 \*\*Affected versions\*\* - Firefox 137.0b7 - Firefox 138.0a1 \*\*Tested platforms\*\* - Affected platforms: All \*\*Preconditions\*\* | Firefox::Sidebar | Firefox::Sidebar |

No names or e-mail addresses are visible. Only 1 of the 5 bounced (Core → Firefox::Sync), close to
the 5.7% dev rate.

## 4. Cross-product bounces (dev)

**70 of 250 dev bounces (28%) started in another product**: Core 44, Toolkit 19, and 7 others with 1 each.
That is under half, so it does not dominate, but these are easier to catch (the rule even picked the
wrong product), so we will **report them separately** from within-Firefox bounces (180).
For reference, 29 of 103 test bounces (28%) are cross-product (count only).

## 5. Test tickets in components never seen in 2025 (counts only)

**162 of 2,992 test tickets (5.4%)** belong to **5 components** that never appear in the 2025 dev set.
The agent cannot route to these (scopes and retrieval come from dev only), so they are flagged
`new_in_2026` and reported separately. Only 4 of them are bounces.

## 6. Bot vs. human bounces (full detail: `results/BOT_CHECK.md`)

Two bot accounts moved bugs between teams: `release-mgmt-account-bot@mozilla.tld` (BugBug's
component mover, 256 moves) and `automation@bmo.tld` (7 moves).

| Set | Bounces | Bot only | Human only | Both |
|---|---|---|---|---|
| All bugs | 744 | 138 (18.5%) | 502 (67.5%) | 104 (14.0%) |
| Without General/Untriaged, 2025 (dev) | 250 | 0 | 249 (99.6%) | 1 |
| Without General/Untriaged, 2026 H1 (test, counts only) | 103 | 0 | 101 (98.1%) | 2 |

Almost all bot moves take bugs out of General/Untriaged. **In the data we actually use, 350 of 353
bounces were made by people and none by a bot alone**, so our task is about human routing mistakes.
