"""Step 1 — Download fixed Firefox bugs (Jan 2025 – Jun 2026) from Mozilla's public Bugzilla API.

Skip this step if the team already has the raw download; see prompts/01_data.md for how to
plug an existing CSV in instead.

Usage:  python src/fetch_bugzilla.py            (resumable: re-run if it stops)
Output: data/raw/bugs.jsonl, data/raw/history.jsonl, data/raw/first_comments.jsonl,
        data/raw/components.json
No API key needed. Mozilla asks for polite use, so we pause between calls.
"""
import json
import time

import requests

from config import CREATED_FROM, CREATED_TO, PRODUCT, RAW

API = "https://bugzilla.mozilla.org/rest"
S = requests.Session()
S.headers["User-Agent"] = "JHU-Carey-BU920624-student-project"


def get(path, params):
    for attempt in range(5):
        r = S.get(f"{API}/{path}", params=params, timeout=60)
        if r.status_code == 200:
            time.sleep(0.3)
            return r.json()
        print(f"  HTTP {r.status_code} on {path}; retry {attempt + 1}")
        time.sleep(5 * (attempt + 1))
    r.raise_for_status()


def done_ids(path):
    if not path.exists():
        return set()
    return {json.loads(l)["id"] for l in path.read_text().splitlines() if l.strip()}


def fetch_bug_list():
    out = RAW / "bugs.jsonl"
    if out.exists():
        print("bugs.jsonl exists — skipping search (delete it to re-download).")
        return [json.loads(l) for l in out.read_text().splitlines()]
    bugs, offset = [], 0
    while True:
        data = get("bug", {
            "product": PRODUCT, "resolution": "FIXED",
            "f1": "creation_ts", "o1": "greaterthaneq", "v1": CREATED_FROM,
            "f2": "creation_ts", "o2": "lessthan", "v2": CREATED_TO,
            "include_fields": "id,summary,product,component,creation_time,type",
            "order": "bug_id", "limit": 500, "offset": offset,
        })
        batch = data.get("bugs", [])
        bugs += batch
        print(f"  fetched {len(bugs)} bugs")
        if len(batch) < 500:
            break
        offset += 500
    out.write_text("\n".join(json.dumps(b) for b in bugs) + "\n")
    return bugs


def fetch_in_batches(ids, endpoint, out_path, parse):
    have = done_ids(out_path)
    todo = [i for i in ids if i not in have]
    print(f"{endpoint}: {len(have)} done, {len(todo)} to go")
    with out_path.open("a") as f:
        for n in range(0, len(todo), 50):
            chunk = todo[n:n + 50]
            data = get(f"bug/{chunk[0]}/{endpoint}", {"ids": chunk[1:]} if len(chunk) > 1 else {})
            for row in parse(data):
                f.write(json.dumps(row) + "\n")
            print(f"  {endpoint}: {min(n + 50, len(todo))}/{len(todo)}")


def parse_history(data):
    for b in data.get("bugs", []):
        yield {"id": b["id"], "history": b.get("history", [])}


def parse_comments(data):
    for bug_id, b in data.get("bugs", {}).items():
        comments = b.get("comments", [])
        first = comments[0] if comments else {}
        # Keep every key of comment 0 so we can check whether it was edited after filing.
        yield {"id": int(bug_id), "first_comment": first, "n_comments": len(comments)}


def fetch_components():
    data = get("product", {"names": PRODUCT, "include_fields": "components.name,components.description,components.is_active"})
    comps = data["products"][0]["components"]
    (RAW / "components.json").write_text(json.dumps(comps, indent=1))
    print(f"components.json: {len(comps)} components with scope descriptions")


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    bugs = fetch_bug_list()
    ids = [b["id"] for b in bugs]
    fetch_in_batches(ids, "history", RAW / "history.jsonl", parse_history)
    fetch_in_batches(ids, "comment", RAW / "first_comments.jsonl", parse_comments)
    fetch_components()
    print("Done. Next: python src/prepare_data.py")
