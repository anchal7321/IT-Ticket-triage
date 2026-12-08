# Step 4: red team results (vague, client-style tickets)

Run on 2026-12-08 with the **frozen** Round 4 agent (claude-haiku-5-5, with claude-sonnet-5-5 double-checking reroutes,
MIN_VOTES 4, TOP_K 8, RISK_THRESHOLD 0.0). Nothing about the agent, its prompt or its settings was changed for this run.
This is a test, not tuning.

Ticket set: `redteam/redteam_tickets.csv`, 40 tickets. 25 starter, 6 written by ChatGPT, 9 written by Claude.
25 are vague (the right action is to ask for details), and 15 are clear (11 should be rerouted, 4 confirmed).
Commands: `python3 src/run_systems.py --split redteam`, then `python3 src/evaluate.py --split redteam`.

## Results table

| System | Vague tickets: asked for details | Clear tickets: right team |
|---|---|---|
| Keyword rules | 0.0% of 25 | 26.7% of 15 |
| Text classifier (logistic regression) | 0.0% of 25 | 46.7% of 15 |
| Plain AI model | 0.0% of 25 | 100.0% of 15 |
| AI agent (ours) | 96.0% of 25 (24) | 40.0% of 15 (6) |

**In plain English:**
- **Vague tickets: the agent did what we wanted.** It asked the customer for details on 24 of 25. None of the other three systems ever
  asked. The keyword rules and the classifier always keep or swap the team. The plain AI model guessed on all 25 vague
  tickets (it confirmed 13 and rerouted 12), so it would send "It's not working" to a team with no information.
- **Clear tickets: the agent did badly.** It picked the right team on only 6 of 15. It got all 4 "confirm" tickets right
  but only 2 of the 11 tickets that needed a reroute. The plain AI model got all 15 right.
- **Why:** the agent's evidence rule says a ticket only moves when at least 4 of the 8 most similar past tickets were fixed by the new team.
  Red-team tickets are written in customer language and are unlike most real Bugzilla bugs, so the similar past tickets
  rarely reach 4 votes. In all 9 misses, the agent's own reason names the correct team and then says the
  4-ticket rule is not met, so it keeps the rule's pick. The rule that kept harm low on dev
  (Step 3) is the same rule that blocks correct moves here.
- **Keyword rules** score 26.7% because they never change a team, so they get only the 4 confirm tickets right.
- **Small numbers:** there are only 40 tickets, 15 clear and 4 confirm. One ticket changes a percentage by 4–7 points, so
  read these numbers as signs, not precise measurements.

## Agent results by author

| Author | Vague: asked for details | Clear: right team |
|---|---|---|
| starter | 15 of 15 | 5 of 10 (3 of 3 confirm, 2 of 7 reroute) |
| chatgpt | 3 of 4 | 0 of 2 (both reroutes missed) |
| claude | 6 of 6 | 1 of 3 (1 of 1 confirm, 0 of 2 reroute) |
| **All** | **24 of 25** | **6 of 15** |

The pattern is the same for every author. Ask-for-details works on vague tickets whoever wrote them, and reroutes fail
for every author. The one vague ticket the agent guessed on was written by ChatGPT. Its tickets are
the subtlest vague ones: they sound specific but leave out *what* "it" is.

## 3 good "missing information" requests

**rt05: "Can't log in" / "Cannot get in anymore."** (rule's pick: about:logins)
> Which login problem occurs: signing in to a Firefox Account (Sync), or logging in to a website using a saved password;
> Exact error message or screen text shown, and which page or dialog is involved; Steps to reproduce, including the
> website or service affected; Firefox version and operating system

Why it's good: the first question goes straight to the routing question. Account sign-in and saved website passwords are handled by
different teams.

**rt26 (ChatGPT): "It works on my other computer" / "I can do it on my home computer, but not on my work laptop."** (rule's pick: Sync)
> Which feature or action fails (e.g., Sync, bookmarks, extensions, a specific web page); Exact steps to reproduce and
> what happens instead; Any error message text shown; Firefox version and OS on both the home computer and the work
> laptop; **Whether the work laptop is managed by an enterprise policy or group policy (GPO)**

Why it's good: it spots that "work laptop" hints at company IT policy (Enterprise Policies), which is exactly what a
good support person would check.

**rt37 (Claude): "Scary warning" / "A message popped up saying something about security…"** (rule's pick: Security)
> Exact text of the warning message (title and body); Which page or action triggered it (e.g., visiting a website,
> opening Firefox, a settings page); Whether the warning appeared on a specific website and its URL; Firefox version
> and operating system

Why it's good: it's short, a non-technical customer can answer every question, and the answers separate a site
certificate warning (Site Identity) from a Firefox notification (Messaging System).

## Vague ticket the agent guessed on (1 of 25)

**rt27 (ChatGPT): "It keeps asking me to sign in" / "Every time I come back, it asks me to sign in again. I already
signed in yesterday."**
Expected: ask for details. The agent **confirmed** the rule's pick (about:logins) with risk 0.7.
Its reason says the ticket "fits Firefox Accounts/Sync" rather than about:logins, but there weren't enough similar past
tickets to reroute, "so this should be confirmed rather than rerouted." The agent could see the rule's pick was probably
wrong. It treated "can't prove a reroute" as "confirm" instead of "ask". The ticket never says what "it" is: a
website, a Firefox account, or the VPN.

## Clear tickets the agent got wrong (9 of 15)

Every miss is a ticket that needed a **reroute**. In each one the agent kept the rule's pick.

| id | author | Rule's pick | Should go to | What the agent said |
|---|---|---|---|---|
| rt17 | starter | Toolbars and Customization | Downloads Panel | "squarely the Downloads Panel's scope", but 0 similar tickets went there, so it confirmed |
| rt18 | starter | Tabbed Browser | Session Restore | "Session Restore's scope", but only 2 of 8 similar, so it confirmed |
| rt19 | starter | Bookmarks & History | about:logins | "the rule's pick is clearly wrong", but only 1 similar, so it confirmed |
| rt22 | starter | Settings UI | Enterprise Policies | "squarely Enterprise Policies scope", but only 1 of 8, so it confirmed |
| rt23 | starter | Downloads Panel | PDF Viewer | "PDF Viewer functionality, not Downloads Panel", but only 1 similar, so it confirmed |
| rt30 | chatgpt | Address Bar | Bookmarks & History | "a bookmarks problem", but 2 of 8, so it confirmed |
| rt31 | chatgpt | Address Bar | Search | "falls under Search's scope", but 3 of 8, so it confirmed |
| rt38 | claude | Settings UI | Site Permissions | "falls under Site Permissions' scope", but 2 of 8, so it confirmed |
| rt39 | claude | Bookmarks & History | Migration | "belongs to Firefox::Migration", but 0 similar, so it confirmed (its reason also mentions Enterprise Policies by mistake) |

**Why:** In all 9 cases the agent understood the ticket and named the correct team in its reason. It
declined to move the ticket because the 4-of-8 evidence rule wasn't met. The rule was added in Step 3 because the
model was making many unsupported reroutes on dev, and it worked there (harm rate passed). But these red-team tickets
are written in customer language and describe problems that are rare in our past Bugzilla data, so the similar-ticket
search seldom finds 4 matches. In each case the agent then **confirmed** the rule's pick, often with a high bounce risk
(0.6–0.85), instead of asking or flagging. That is the costly part. A human reading "risk 0.85, rule's pick is clearly
wrong" would move the ticket, but our pipeline treats every confirm the same and doesn't flag it.

For comparison, the plain AI model (no evidence rule) got all 15 clear tickets right. But it also guessed on all 25 vague ones.
The plain model is right when the ticket is clear and guesses when it isn't. The agent is cautious: it asks when the ticket is vague, and when
the ticket is clear but unlike past bugs, it keeps the rule's pick.

## Limitations and possible next steps (not applied: the agent is frozen)

- The evidence rule leans on past tickets. For customer-style tickets about less common teams it rarely has 4 matches,
  so the agent falls back to the rule's pick. This is a real limitation for a customer-facing help desk.
- Possible next step, for a future version only: when the agent thinks the rule's pick is wrong but the evidence is thin,
  it should **ask for details or flag the ticket for a person** instead of confirming. In this run that would have caught
  9 reroute misses and the rt27 guess. Any such change would have to be tuned on dev and checked again on dev metrics (harm rate) first.
- The red team is small (40 tickets, written by us, ChatGPT and Claude, not real customers). Read it as a sign of
  behaviour, not a measured rate.
