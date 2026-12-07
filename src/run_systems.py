"""Step 3 — Run the systems on a split and save every decision.

Examples
  python src/run_systems.py --split dev --sample 300 --mock     # free pipeline test, no API calls
  python src/run_systems.py --split dev --sample 300            # tune prompts on 2025 data
  python src/run_systems.py --split redteam                     # vague, client-style tickets
  python src/run_systems.py --split test --final                # ONE final run on locked 2026 data
  python src/run_systems.py --split dev --sample 1000 --seed 7 --tag fresh   # confirm on a fresh sample
  python src/run_systems.py --split dev --holdout-from 2025-10-01            # time check (see below)

Output: results/<split>_<system>.csv  (one row per ticket per system), or
        results/<split>_<tag>_<system>.csv with --tag, so extra checks never overwrite the main results.

Time check (--holdout-from DATE, dev only): every system learns only from dev tickets filed BEFORE
DATE and is scored on the dev tickets filed on/after it. This mimics the real 2025 -> 2026 test:
learn from the past, handle newer tickets.
"""
import argparse
import datetime
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from agent import USE_CLF, build_system_prompt, triage
from baselines import KeywordRules, TextClassifier, plain_llm
from config import MAX_WORKERS, PROCESSED, REDTEAM, RESULTS
from retrieval import PastTickets


def load_split(args):
    if args.split == "dev":
        df = pd.read_csv(PROCESSED / "dev.csv")
        if args.holdout_from:
            df = df[df.created >= args.holdout_from]
    elif args.split == "redteam":
        df = pd.read_csv(REDTEAM / "redteam_tickets.csv")
        df["bounced"] = df.expected_action != "confirm"
    else:
        if not args.final:
            sys.exit("The test set is LOCKED. Run it once, at the end, with --final.")
        lock = RESULTS / "TEST_LOCK.txt"
        if lock.exists() and not args.rerun:
            sys.exit(f"Test set already run ({lock.read_text().strip()}). Re-running after looking at "
                     "results is test-set tuning. If you must, add --rerun and disclose it in the deck.")
        RESULTS.mkdir(exist_ok=True)
        lock.write_text(f"final test run at {datetime.datetime.now():%Y-%m-%d %H:%M}\n")
        df = pd.read_csv(PROCESSED / "test.csv")
    df["first_comment"] = df.first_comment.fillna("")
    if args.sample and args.sample < len(df):
        # stratified: same bounce rate as the full split
        parts = [g.sample(round(args.sample * len(g) / len(df)), random_state=args.seed)
                 for _, g in df.groupby("bounced")]
        df = pd.concat(parts)
    return df.reset_index(drop=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=["dev", "test", "redteam"], required=True)
    p.add_argument("--systems", default="keyword,logreg,plain,agent")
    p.add_argument("--sample", type=int, default=0, help="random stratified subset size (0 = all)")
    p.add_argument("--seed", type=int, default=42, help="change for a fresh dev sample")
    p.add_argument("--mock", action="store_true", help="no API calls; fake LLM answers")
    p.add_argument("--final", action="store_true")
    p.add_argument("--rerun", action="store_true")
    p.add_argument("--tag", default="", help="label added to result file names, e.g. fresh")
    p.add_argument("--holdout-from", default="", metavar="YYYY-MM-DD",
                   help="dev only: learn from tickets before this date, score tickets from it on")
    args = p.parse_args()
    if args.holdout_from and args.split != "dev":
        sys.exit("--holdout-from only works with --split dev.")
    if args.holdout_from and not args.tag:
        args.tag = "from" + args.holdout_from.replace("-", "")

    dev = pd.read_csv(PROCESSED / "dev.csv")
    dev["first_comment"] = dev.first_comment.fillna("")
    if args.holdout_from:
        dev = dev[dev.created < args.holdout_from].reset_index(drop=True)
        print(f"Time check: learning from {len(dev)} dev tickets filed before {args.holdout_from}")
    scopes = json.loads((PROCESSED / "scopes.json").read_text())
    team_names = sorted(scopes)
    df = load_split(args)
    print(f"{args.split}: {len(df)} tickets, {df.bounced.sum()} bounces")

    past = PastTickets(dev)
    systems = args.systems.split(",")
    rules = KeywordRules(dev)
    clf = TextClassifier(dev) if "logreg" in systems or ("agent" in systems and USE_CLF) else None
    system_prompt = build_system_prompt(scopes)
    runners = {
        "keyword": lambda r: rules.review(r),
        "logreg": lambda r: clf.review(r),
        "plain": lambda r: plain_llm(r, team_names, mock=args.mock),
        "agent": lambda r: triage(r, past, scopes, system_prompt, clf=clf, mock=args.mock),
    }
    RESULTS.mkdir(exist_ok=True)
    for name in systems:
        rows = df.to_dict("records")
        with ThreadPoolExecutor(MAX_WORKERS if name not in ("keyword", "logreg") else 1) as pool:
            outs = list(pool.map(runners[name], rows))
        res = pd.concat([df.reset_index(drop=True), pd.DataFrame(outs)], axis=1)
        path = RESULTS / f"{args.split}{'_' + args.tag if args.tag else ''}_{name}.csv"
        res.to_csv(path, index=False)
        print(f"  {name:8s} -> {path.name}  ({(res.action != 'confirm').mean():.1%} flagged)")
    print("Next: python src/evaluate.py --split", args.split, f"--tag {args.tag}" if args.tag else "")


if __name__ == "__main__":
    main()
