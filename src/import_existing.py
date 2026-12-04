"""Option A of prompts/01_data.md: convert our existing CSV download into the raw files
prepare_data.py expects, instead of re-downloading everything.

Input:  data/raw/recent_firefox_bugs.csv   (never commit: contains e-mail addresses)
Output: data/raw/bugs.jsonl, data/raw/first_comments.jsonl            (from the CSV)
        data/raw/history.jsonl, data/raw/components.json               (--fetch-missing)

The CSV has no change history (needed for the title at filing and the first team) and no
component descriptions (team scopes), so `--fetch-missing` downloads only those two pieces
with the functions in fetch_bugzilla.py. It is resumable: re-run if it stops.

Usage (from src/):  python import_existing.py [--fetch-missing]
"""
import argparse
import json

import pandas as pd

from config import PRODUCT, RAW

CSV = RAW / "recent_firefox_bugs.csv"


def split_team(team):
    """'Firefox / Sidebar' -> ('Firefox', 'Sidebar'). Split at the first ' / ' only,
    because some component names contain a slash (e.g. 'Mozilla Localizations / sr / Serbian')."""
    product, component = team.split(" / ", 1)
    return product, component


def convert():
    df = pd.read_csv(CSV)
    print(f"Read {len(df)} bugs from {CSV.name}")

    # final_team is only the component name; every bug in the file ends in the Firefox product.
    with (RAW / "bugs.jsonl").open("w", encoding="utf-8") as f:
        for r in df.itertuples():
            f.write(json.dumps({
                "id": int(r.bug_id), "summary": r.title, "product": PRODUCT,
                "component": r.final_team, "creation_time": r.opened, "type": None,
            }) + "\n")

    # The CSV 'description' is the first comment (comment 0). It has no edit marker, so
    # prepare_data.py will report 0 edited first comments for this source.
    with (RAW / "first_comments.jsonl").open("w", encoding="utf-8") as f:
        for r in df.itertuples():
            text = "" if pd.isna(r.description) else str(r.description)
            f.write(json.dumps({"id": int(r.bug_id), "first_comment": {"text": text},
                                "n_comments": None}) + "\n")
    print("Wrote bugs.jsonl and first_comments.jsonl")
    return [int(i) for i in df.bug_id]


def fetch_missing(ids):
    from fetch_bugzilla import fetch_components, fetch_in_batches, parse_history
    fetch_in_batches(ids, "history", RAW / "history.jsonl", parse_history)
    fetch_components()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch-missing", action="store_true",
                    help="download change history + component descriptions from Bugzilla")
    args = ap.parse_args()
    ids = convert()
    if args.fetch_missing:
        fetch_missing(ids)
    print("Next: python prepare_data.py")
