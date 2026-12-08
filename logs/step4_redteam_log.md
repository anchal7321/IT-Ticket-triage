# Step 4 red team: session log

Date: 2026-12-08. Branch: `step4-redteam`. Tool: Claude Code (claude-opus-5-5).
The agent was frozen (Round 4) for the whole session. No change was made to `src/agent.py`, the prompt or any setting.
`data/processed/test.csv` was never opened.

Note: the 6 tickets marked `author = chatgpt` (rt26–rt31) were written with ChatGPT and added word for word.

---

## Prompt 1

```
Read prompts/04_redteam.md. We are doing Step 4 on the step4-redteam branch. The agent is FROZEN, so do not change src/agent.py, the prompt, or any setting. Never open test.csv. Do not run any API calls yet.

Open redteam/redteam_tickets.csv and data/processed/scopes.json.

1. Check that every rule_pick and expected_team is an exact team name in scopes.json. Tell me if anything needs fixing.

2. Add a new column called "author". Set it to "starter" for the 25 existing tickets.

3. Add these 6 tickets, written by ChatGPT, with author = "chatgpt". Keep the wording exactly:
   - rt26 | It works on my other computer | I can do it on my home computer, but not on my work laptop. Both use Firefox. | rule_pick: Firefox::Sync | ask_for_details | (no expected_team)
   - rt27 | It keeps asking me to sign in | Every time I come back, it asks me to sign in again. I already signed in yesterday. | rule_pick: Firefox::about:logins | ask_for_details | (no expected_team)
   - rt28 | The wrong thing opens | When I click the link, something else opens instead of what I wanted. | rule_pick: Firefox::Tabbed Browser | ask_for_details | (no expected_team)
   - rt29 | My changes did not stay | I changed it yesterday, but today it is back to the old one. | rule_pick: Firefox::Settings UI | ask_for_details | (no expected_team)
   - rt30 | The bookmark is saved, but the list stays empty | I click the star to save a page. Firefox says it is saved, but it does not appear in my bookmarks list. If I restart Firefox, it appears. | rule_pick: Firefox::Address Bar | reroute | expected_team: Firefox::Bookmarks & History
   - rt31 | The search box uses the wrong website | I set DuckDuckGo as my default search engine. Searches from the address bar use DuckDuckGo, but searches from the search box next to it still use Google. | rule_pick: Firefox::Address Bar | reroute | expected_team: Firefox::Search

4. Then write 9 more tickets with author = "claude", so we have 40 in total: 6 more vague ones (ask_for_details) and 3 clear client-style ones (written the way a non-technical customer writes, no Firefox jargon). Write them from the team scopes. Every expected_team must be a team in scopes.json.

5. Show me the 9 new Claude tickets in a table before saving. Do not save yet.
```

**What Claude did:**
- Read the Step 4 instructions, the 25 starter tickets and the 47 team names in `scopes.json`. Confirmed that the last
  CHANGELOG row says FROZEN.
- Checked every `rule_pick` and `expected_team`: all 25 starter tickets and all 6 ChatGPT tickets use exact team names.
  Nothing needed fixing.
- Drafted 9 Claude tickets from the team descriptions only, not from test.csv:
  - rt32–rt37: vague (no sound, everything moved, one website won't open, wrong language, can't save my file, scary
    security warning).
  - rt38–rt40: clear, in customer language: microphone blocked on video calls goes to Site Permissions; bookmarks
    didn't come over from Chrome goes to Migration; a Spanish site no longer offers English stays with Translations.
- Showed them in a table without saving.
- **Mistake:** Claude said the 40-ticket set would have 10 reroute and 5 confirm tickets. That was wrong: it is 11
  reroute and 4 confirm. The mistake was corrected after Prompt 2.

## Prompt 2

```
The tickets look good. Save them.
Then recount from the saved file: how many tickets have expected_action = reroute, confirm, and ask_for_details? I count 11 reroute and 4 confirm, not 10 and 5. Also show the count by author (starter, chatgpt, claude). Do not run any API calls yet.
```

**What Claude did:**
- Saved `redteam/redteam_tickets.csv` with 40 tickets and the new `author` column. The ChatGPT wording was kept exactly.
- Recounted from the saved file and confirmed the user's count was right: **25 ask_for_details, 11 reroute,
  4 confirm**. Claude's earlier "10 and 5" had counted three starter reroute tickets (rt22, rt23, rt25) as confirms.
- Count by author: starter 25 (15 vague, 7 reroute, 3 confirm), chatgpt 6 (4 vague, 2 reroute), claude 9 (6 vague,
  2 reroute, 1 confirm).
- Checked again that all 40 IDs are unique and every team name is valid. No API calls.

## Prompt 3

```
Now run the red team test. This uses the API.
1. Before running, tell me roughly how many API calls it will make and the rough cost.
2. Run: python3 src/run_systems.py --split redteam   then   python3 src/evaluate.py --split redteam
3. Explain the results table in simple English.
4. Also show the agent's results by author (starter, chatgpt, claude): on vague tickets, how often did it ask for details? On clear tickets, how often did it pick the right team?
5. For the agent, show 3 good "missing information" requests, any vague ticket it guessed on, and any clear ticket it got wrong (and why).
6. Save all of this to results/redteam_examples.md.
Do not change the agent, the prompt, or any setting, even if the results are bad. This is a test, not tuning.
```

**What Claude did:**
- Estimated 80–95 API calls at well under $1: 40 for the plain AI model, 40 for the agent, plus a Sonnet double-check for
  each reroute that clears the evidence guard. The actual run made 82 calls: 40 plain, 40 agent and 2 Sonnet reviews.
- Ran both commands with the frozen agent.
- Explained the results, broke them down by author, picked examples, and saved everything to
  `results/redteam_examples.md`.
- Made no changes to the agent, the prompt or any setting.

## Prompt 4

```
1. Save a clean log of this session to logs/step4_redteam_log.md: the exact prompts I gave you word for word, a short summary of what you did after each one (including the miscount you corrected), and the key results. Note that the 6 "chatgpt" tickets were written with ChatGPT. No names or e-mail addresses.
2. Add one row to results/CHANGELOG.md: today's date, "Zoe (via Claude Code)", "Step 4 red team: 40 tickets (25 starter, 6 ChatGPT, 9 Claude), frozen Round 4 agent, no changes", and the key results: agent asked for details on 24 of 25 vague tickets (other systems 0); right team on 6 of 15 clear tickets (all 4 confirms, 2 of 11 reroutes; the evidence guard blocked 9 reroutes where the agent named the right team). Mark it as a test, not tuning.
3. Run "git status" and show me which files will be saved.
4. Commit with the message "Step 4 red team done", push the branch, and open a pull request into main. Give me the link.
```

**What Claude did:** wrote this log, added the CHANGELOG row (marked as a test, not tuning), showed `git status`,
then committed, pushed and opened a pull request into main.

---

## Key results

| System | Vague tickets: asked for details | Clear tickets: right team |
|---|---|---|
| Keyword rules | 0 of 25 | 4 of 15 (26.7%) |
| Text classifier | 0 of 25 | 7 of 15 (46.7%) |
| Plain AI model | 0 of 25 | 15 of 15 (100%) |
| **AI agent (ours)** | **24 of 25 (96%)** | **6 of 15 (40%)** |

Agent by author:

| Author | Vague: asked for details | Clear: right team |
|---|---|---|
| starter | 15 of 15 | 5 of 10 |
| chatgpt | 3 of 4 | 0 of 2 |
| claude | 6 of 6 | 1 of 3 |

- **What worked:** the agent is the only system that asks the customer for details on vague tickets. The plain AI model
  guessed on all 25.
- **What didn't:** on clear tickets the agent got all 4 confirms right but only 2 of 11 reroutes. In all 9 misses its
  reason named the correct team, but the 4-of-8 evidence rule was not met, so it kept the rule's pick, often while
  rating the bounce risk 0.6–0.85.
- **Vague ticket it guessed on:** rt27 (ChatGPT, "It keeps asking me to sign in"). It kept the rule's pick instead of
  asking.
- **Not applied (agent frozen):** a possible next step is to ask for details or flag the ticket for a person, instead
  of confirming, when the agent thinks the rule's pick is wrong but the evidence is thin. It would have to be tuned on
  dev first.
- **Small sample:** 40 tickets, not written by real customers. Read these numbers as signs of behaviour, not measured
  rates.
- Full details and examples: `results/redteam_examples.md`.
