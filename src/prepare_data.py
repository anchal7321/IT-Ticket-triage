"""Step 2 — Turn the raw download into clean dev/test tables.

What it does (each line maps to a promise on proposal slide 2):
  * title AT FILING (undoes later title edits using the change history)
  * first product/component = the "rule's pick"; final component = reference answer
  * bounce = first product or component differs from the final one
  * removes names / e-mail addresses from text
  * removes broad catch-all components (config.BROAD_COMPONENTS)
  * 2025 -> dev.csv (build the tool); Jan–Jun 2026 -> test.csv (LOCKED until final run)
  * flags components that appear only in 2026 (reported separately)
  * checks whether the first comment was edited after filing

Usage:  python src/prepare_data.py
"""
import json
import re

import pandas as pd

from config import BROAD_COMPONENTS, DEV_END, PROCESSED, PRODUCT, RAW

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
# Hidden addresses, e.g. "name [at] mozilla.com", "name (at) example (dot) org" (found in synced tickets)
_AT, _DOT = r"\s*[\[({<]\s*at\s*[\])}>]\s*", r"\s*(?:[\[({<]\s*dot\s*[\])}>]|\.)\s*"
HIDDEN_EMAIL = re.compile(rf"[\w.+-]+{_AT}[\w-]+(?:{_DOT}[\w-]+)+", re.I)
# "@handle" mentions (GitHub/Matrix style). Keeps code keywords (@param, @media, ...) and package or
# path forms like "@mozilla/foo" or "@mozilla.org/x" (followed by /, :, or a dot plus more text).
AT_HANDLE = re.compile(r"(?:(?<=[\s(\[`*\"])|^)@(?!(?:param|property|example|media|import|supports|"
                       r"keyframes|font-face|layer|container|returns|type|deprecated|override)\b)"
                       r"[A-Za-z][\w-]*(?![\w/:@-]|\.\w)")
NICK = re.compile(r"(?:(?<=[\s(\[])|^):[A-Za-z][\w\-]+")     # Bugzilla ":nick" handles
NAMED = re.compile(r"\b(?:Reporter|Thanks|Hi|Hello|cc|ni\?)\s*[:,]?\s+[A-Z][a-z]+(?:\s[A-Z][a-z]+)?")


def scrub(text):
    text = HIDDEN_EMAIL.sub("[email]", text or "")
    text = EMAIL.sub("[email]", text)
    text = AT_HANDLE.sub("[user]", text)
    text = NICK.sub("[user]", text)
    return NAMED.sub(lambda m: m.group(0).split()[0] + " [name]", text)


def load_jsonl(name):
    return {r["id"]: r for r in (json.loads(l) for l in (RAW / name).read_text().splitlines() if l.strip())}


def original_values(history, final):
    """Walk the change log oldest-first; the first 'removed' value of a field is its value at filing."""
    orig = dict(final)
    seen = set()
    for event in sorted(history, key=lambda e: e["when"]):
        for ch in event["changes"]:
            f = ch["field_name"]
            if f in orig and f not in seen:
                orig[f] = ch["removed"]
                seen.add(f)
    return orig


def main():
    bugs = load_jsonl("bugs.jsonl")
    hist = load_jsonl("history.jsonl")
    comm = load_jsonl("first_comments.jsonl")
    rows, edited_keys = [], set()
    for bid, b in bugs.items():
        h = hist.get(bid, {}).get("history", [])
        final = {"summary": b["summary"], "product": b["product"], "component": b["component"]}
        orig = original_values(h, final)
        fc = comm.get(bid, {}).get("first_comment", {})
        # Edited-comment check: BMO marks edited comments; record any edit-related keys we see.
        keys = {k for k in fc if any(w in k.lower() for w in ("edit", "revision"))}
        edited_keys |= keys
        edited = any(bool(fc.get(k)) for k in keys)
        rows.append({
            "id": bid,
            "created": b["creation_time"],
            "title": scrub(orig["summary"]),
            "first_comment": scrub(fc.get("text", "")),
            "rule_pick": f'{orig["product"]}::{orig["component"]}',
            "final_team": f'{final["product"]}::{final["component"]}',
            "first_comment_edited": edited,
        })
    df = pd.DataFrame(rows)
    df["bounced"] = df.rule_pick != df.final_team
    df["cross_product"] = ~df.rule_pick.str.startswith(PRODUCT + "::")
    print(f"Loaded {len(df)} bugs; bounce rate {df.bounced.mean():.1%}")
    print(f"Edit-related comment keys found: {sorted(edited_keys) or 'none'}; "
          f"edited first comments: {df.first_comment_edited.sum()}")

    comp = lambda s: s.str.split("::").str[1]
    broad = comp(df.final_team).isin(BROAD_COMPONENTS) | comp(df.rule_pick).isin(BROAD_COMPONENTS)
    print(f"Removing {broad.sum()} bugs with a broad component ({', '.join(sorted(BROAD_COMPONENTS))})")
    df = df[~broad]

    dev = df[df.created < DEV_END].copy()
    test = df[df.created >= DEV_END].copy()
    dev_teams = set(dev.final_team)
    test["new_in_2026"] = ~test.final_team.isin(dev_teams)
    dev["new_in_2026"] = False

    PROCESSED.mkdir(parents=True, exist_ok=True)
    dev.to_csv(PROCESSED / "dev.csv", index=False)
    test.to_csv(PROCESSED / "test.csv", index=False)

    # Team scopes = Bugzilla component descriptions (what each "team" owns).
    comps = json.loads((RAW / "components.json").read_text())
    scopes = {f"{PRODUCT}::{c['name']}": re.sub("<[^>]+>", "", c.get("description") or "").strip()
              for c in comps if c["name"] not in BROAD_COMPONENTS}
    scopes = {t: d for t, d in scopes.items() if t in dev_teams}  # only teams the tool may route to
    (PROCESSED / "scopes.json").write_text(json.dumps(scopes, indent=1))

    summary = {
        "dev_rows": len(dev), "test_rows": len(test),
        "dev_bounce_rate": round(dev.bounced.mean(), 4), "test_bounce_rate": round(test.bounced.mean(), 4),
        "teams_in_dev": len(dev_teams), "test_rows_new_component": int(test.new_in_2026.sum()),
        "cross_product_bounces_dev": int((dev.bounced & dev.cross_product).sum()),
    }
    (PROCESSED / "data_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))
    print("Done. Next: python src/run_systems.py --split dev --sample 300")


if __name__ == "__main__":
    main()
