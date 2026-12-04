"""Teacher's question: how many bounces were made by Mozilla's bot (BugBug) instead of humans?

The change history (data/raw/history.jsonl) records WHO made each product/component change.
For every bounce (first team != final team, same definition as prepare_data.py) we look at the
accounts that moved the bug and label the bounce:
    bot    = every team move was made by a bot account
    human  = every team move was made by a person
    mixed  = both bots and people moved it
We also count individual moves. Reported for all bugs and after removing General/Untriaged.
Counts only: no ticket text is read, and human accounts are never written out (only bots).

Usage (from src/):  python bot_check.py      -> results/BOT_CHECK.md
"""
import re
from collections import Counter

import pandas as pd

from config import BROAD_COMPONENTS, DEV_END, RESULTS
from prepare_data import load_jsonl, original_values

# Automation accounts on bugzilla.mozilla.org use bot-style names / non-personal domains.
BOT = re.compile(r"bot|\.tld$|\.bugs$|^nobody@|automation|treeherder|bugmon", re.I)
# BugBug's component auto-moves are made by Release Management's bot account.
BUGBUG_ACCOUNT = "release-mgmt-account-bot@mozilla.tld"
TEAM_FIELDS = {"product", "component"}


def is_bot(who):
    return bool(BOT.search(who or ""))


def mask(who):
    """Show a human account only as 'ab***@domain', for the terminal sanity check."""
    user, _, dom = (who or "?").partition("@")
    return f"{user[:2]}***@{dom}"


def build():
    bugs, hist = load_jsonl("bugs.jsonl"), load_jsonl("history.jsonl")
    rows, moves = [], []
    for bid, b in bugs.items():
        h = hist.get(bid, {}).get("history", [])
        final = {"summary": b["summary"], "product": b["product"], "component": b["component"]}
        orig = original_values(h, final)
        movers = [e["who"] for e in h if any(c["field_name"] in TEAM_FIELDS for c in e["changes"])]
        moves += [(bid, w) for w in movers]
        bots = [w for w in movers if is_bot(w)]
        kind = ("none" if not movers else "bot" if len(bots) == len(movers)
                else "human" if not bots else "mixed")
        rows.append({
            "id": bid, "split": "dev" if b["creation_time"] < DEV_END else "test",
            "first_comp": orig["component"], "final_comp": final["component"],
            "bounced": (orig["product"], orig["component"]) != (final["product"], final["component"]),
            "kind": kind, "n_moves": len(movers), "n_bot_moves": len(bots),
            "bugbug_moved": BUGBUG_ACCOUNT in movers,
        })
    return pd.DataFrame(rows), pd.DataFrame(moves, columns=["id", "who"])


def summarize(df, label):
    b = df[df.bounced]
    k = b.kind.value_counts()
    line = lambda n: f"{n} ({n / max(len(b), 1):.1%})"
    return (f"| {label} | {len(df)} | {len(b)} ({b.shape[0] / len(df):.1%}) | {line(k.get('bot', 0))} | "
            f"{line(k.get('human', 0))} | {line(k.get('mixed', 0))} | {line(int(b.bugbug_moved.sum()))} | "
            f"{int(b.n_bot_moves.sum())} / {int(b.n_moves.sum())} |")


def main():
    df, moves = build()
    who = Counter(moves.who)
    bots = sorted(((w, n) for w, n in who.items() if is_bot(w)), key=lambda x: -x[1])
    humans = [(w, n) for w, n in who.most_common() if not is_bot(w)]

    # Sanity check for missed bots: the busiest "human" movers, masked, in the terminal only.
    print("Bot accounts that moved bugs:", bots)
    print("Busiest human movers (masked):", [(mask(w), n) for w, n in humans[:10]])
    print("Bugs never moved between teams:", int((df.n_moves == 0).sum()))

    broad = df.first_comp.isin(BROAD_COMPONENTS) | df.final_comp.isin(BROAD_COMPONENTS)
    dev = df.split == "dev"   # 2026 rows are only counted, never opened
    header = ("| Set | Bugs | Bounces | Bot-only | Human-only | Mixed | BugBug account involved | "
              "Bot moves / all moves (bounced bugs) |\n|---|---|---|---|---|---|---|---|")
    table = "\n".join([header,
                       summarize(df, "**All bugs**, both years"),
                       summarize(df[dev], "All bugs, 2025 (dev)"),
                       summarize(df[~dev], "All bugs, 2026 H1 (test, counts only)"),
                       summarize(df[~broad], "**Without General/Untriaged**, both years"),
                       summarize(df[~broad & dev], "Without General/Untriaged, 2025 (dev)"),
                       summarize(df[~broad & ~dev], "Without General/Untriaged, 2026 H1 (test, counts only)")])
    bot_list = "\n".join(f"- `{w}`: {n} team moves" for w, n in bots) or "- none found"

    kept = df[~broad & df.bounced]
    all_b = df[df.bounced]
    answer = (f"Across all {len(df)} bugs, {(all_b.kind == 'bot').sum()} of {len(all_b)} bounces were made "
              f"only by bots and {(all_b.kind == 'mixed').sum()} by bots and people together. Bot moves almost "
              f"all involve General/Untriaged. After removing those broad components, "
              f"{(kept.kind != 'human').sum()} of {len(kept)} bounces involve a bot "
              f"({(kept.kind == 'bot').sum()} bot-only); the other {(kept.kind == 'human').sum()} were made by people.")
    report = f"""# Bot check: who made the bounces?

Question from our teacher: how many bounces were made by Mozilla's bot (BugBug) instead of humans?

**Short answer.** {answer}

**Method.** A bounce = the first product/component differs from the final one
(the same rule as `prepare_data.py`, rebuilt from the Bugzilla change history). For every bounced bug we
looked at each product/component change and the account that made it (`who` in the history).
A bounce is *bot-only* if every team move was made by a bot account, *human-only* if every move was made
by a person, and *mixed* if both were involved. Bot accounts were found by name pattern (`bot`, `.tld`,
`.bugs`, `nobody@`, ...) and the busiest remaining accounts were checked by hand.
"BugBug account involved" = `{BUGBUG_ACCOUNT}` made at least one of the moves.

## Results

{table}

## Bot accounts that moved bugs (all {len(df)} bugs)

{bot_list}

{len(humans)} distinct human accounts made the other team moves (not listed, to keep names out).

## Caveats
- The history only says *which account* moved a bug. BugBug's component moves are made by
  `{BUGBUG_ACCOUNT}`, but that account also runs other Release Management rules, so "BugBug account"
  is an upper bound for BugBug itself (the bot's comment, which names BugBug, is not in the history).
- A bot moving a bug can still be "right": BugBug mostly moves bugs out of General/Untriaged, which is
  why its share drops once those broad components are removed.
- Test (2026) rows were only counted, never opened.
"""
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "BOT_CHECK.md").write_text(report, encoding="utf-8")
    print(table)
    print("Wrote results/BOT_CHECK.md")


if __name__ == "__main__":
    main()
