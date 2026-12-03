# Bot check: who made the bounces?

Question from our teacher: how many bounces were made by Mozilla's bot (BugBug) instead of humans?

**Short answer.** Across all 7918 bugs, 138 of 744 bounces were made only by bots and 104 by bots and people together. Bot moves almost all involve General/Untriaged. After removing those broad components, 3 of 353 bounces involve a bot (0 bot-only); the other 350 were made by people.

**Method.** A bounce = the first product/component differs from the final one
(the same rule as `prepare_data.py`, rebuilt from the Bugzilla change history). For every bounced bug we
looked at each product/component change and the account that made it (`who` in the history).
A bounce is *bot-only* if every team move was made by a bot account, *human-only* if every move was made
by a person, and *mixed* if both were involved. Bot accounts were found by name pattern (`bot`, `.tld`,
`.bugs`, `nobody@`, ...) and the busiest remaining accounts were checked by hand.
"BugBug account involved" = `release-mgmt-account-bot@mozilla.tld` made at least one of the moves.

## Results

| Set | Bugs | Bounces | Bot-only | Human-only | Mixed | BugBug account involved | Bot moves / all moves (bounced bugs) |
|---|---|---|---|---|---|---|---|
| **All bugs**, both years | 7918 | 744 (9.4%) | 138 (18.5%) | 502 (67.5%) | 104 (14.0%) | 240 (32.3%) | 242 / 932 |
| All bugs, 2025 (dev) | 4717 | 487 (10.3%) | 80 (16.4%) | 350 (71.9%) | 57 (11.7%) | 136 (27.9%) | 137 / 606 |
| All bugs, 2026 H1 (test, counts only) | 3201 | 257 (8.0%) | 58 (22.6%) | 152 (59.1%) | 47 (18.3%) | 104 (40.5%) | 105 / 326 |
| **Without General/Untriaged**, both years | 7378 | 353 (4.8%) | 0 (0.0%) | 350 (99.2%) | 3 (0.8%) | 1 (0.3%) | 3 / 371 |
| Without General/Untriaged, 2025 (dev) | 4386 | 250 (5.7%) | 0 (0.0%) | 249 (99.6%) | 1 (0.4%) | 0 (0.0%) | 1 / 260 |
| Without General/Untriaged, 2026 H1 (test, counts only) | 2992 | 103 (3.4%) | 0 (0.0%) | 101 (98.1%) | 2 (1.9%) | 1 (1.0%) | 2 / 111 |

## Bot accounts that moved bugs (all 7918 bugs)

- `release-mgmt-account-bot@mozilla.tld`: 256 team moves
- `automation@bmo.tld`: 7 team moves

200 distinct human accounts made the other team moves (not listed, to keep names out).

## Caveats
- The history only says *which account* moved a bug. BugBug's component moves are made by
  `release-mgmt-account-bot@mozilla.tld`, but that account also runs other Release Management rules, so "BugBug account"
  is an upper bound for BugBug itself (the bot's comment, which names BugBug, is not in the history).
- A bot moving a bug can still be "right": BugBug mostly moves bugs out of General/Untriaged, which is
  why its share drops once those broad components are removed.
- Test (2026) rows were only counted, never opened.
