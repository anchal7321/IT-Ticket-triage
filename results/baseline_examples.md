# Plain AI model: three wrong reroutes (Step 2.3)

Source: `results/dev_plain.csv` (1,000-ticket dev sample, seed 42). The plain model sees only the ticket and the
list of team names; it has no past cases and no team scopes. In all three tickets below, the keyword rule's pick
was already correct (no bounce), and the plain model moved the ticket to the wrong team.

Overall: the plain model rerouted 384 of 1,000 tickets; 346 of those reroutes went to a wrong team
(336 were tickets that were already correct, 10 were bounces sent to another wrong team).

| # | Ticket (title) | Rule's pick = right team | Plain model moved it to | Why it went wrong (one line) |
|---|---|---|---|---|
| 1 | Unable to select any options from the Manage Tab group panel with the Enter key | Tabbed Browser | Tabbed Browser: Tab Groups | It matched the team *name*; past cases show 200 tab-group tickets went to Tabbed Browser and only 2 to "Tab Groups". |
| 2 | Prepare weather suggestions UI strings for l10n | Address Bar | Search | "Suggestions" sounded like search, but past weather tickets went to New Tab Page (48) and Address Bar (21), never to Search. |
| 3 | Replace fixed frecency thresholds with a function | Address Bar | Bookmarks & History | It linked "frecency" to the history database; past frecency tickets went to New Tab Page (22) and Address Bar (7), only 1 to Bookmarks & History. |

## What this shows (for the deck)
- The plain model routes by what a team's **name sounds like**, not by where similar tickets **actually go**.
- Example 1 is the most common error: 61 of its wrong moves sent tab-group tickets from Tabbed Browser to
  "Tabbed Browser: Tab Groups". Even that team's written scope says tab groups belong there, so scopes alone
  would not fix it; **past cases** would.
- This is why the agent gets similar past tickets (retrieval) on top of the team scopes.

Counts of past tickets are from the dev split (4,386 tickets, 2025), matching the word in the title or first
comment, by final team.
