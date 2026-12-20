"""pass@k and pass^k for the frozen agent on the 40 red-team tickets.

    python src/passk_redteam.py --runs 3

- Runs the FROZEN agent (no change to agent.py, prompts or settings) k times on redteam/redteam_tickets.csv.
- Never touches the 2026 test set.
- Bypasses the LLM cache so every run makes fresh API calls, WITHOUT reading or writing data/llm_cache.jsonl.
- A ticket is correct when the action matches expected_action and, for clear tickets (confirm / reroute),
  the team also matches expected_team. Vague tickets have no expected team (blank in the file), so only the
  action is checked; this is the same rule evaluate.py uses for the red team.
- pass@k = share of tickets correct in at least 1 of k runs; pass^k = share correct in all k runs.
- Writes results/passk_redteam.md and results/passk_redteam_runs.csv. No other results file is changed.
"""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

import llm
from agent import USE_CLF, build_system_prompt, triage
from config import MAX_WORKERS, PROCESSED, REDTEAM, RESULTS, AGENT_MODEL, REVIEW_MODEL
from retrieval import PastTickets

# Fresh calls: empty in-memory cache, and never write to the cache file.
llm._cache = {}
llm._load_cache = lambda: llm._cache
llm._save = lambda key, value: None


def correct(row, out):
    if out["action"] != row["expected_action"]:
        return False
    if row["expected_action"] == "ask_for_details":
        return True
    return out["team"] == row["expected_team"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--runs", type=int, default=3)
    args = p.parse_args()
    assert not USE_CLF, "agent is expected to be the frozen Round 4 version (USE_CLF False)"

    dev = pd.read_csv(PROCESSED / "dev.csv")
    dev["first_comment"] = dev.first_comment.fillna("")
    scopes = json.loads((PROCESSED / "scopes.json").read_text())
    df = pd.read_csv(REDTEAM / "redteam_tickets.csv")
    df["first_comment"] = df.first_comment.fillna("")
    df["expected_team"] = df.expected_team.fillna("")
    past = PastTickets(dev)
    system_prompt = build_system_prompt(scopes)
    rows = df.to_dict("records")

    records = []
    for k in range(1, args.runs + 1):
        with ThreadPoolExecutor(MAX_WORKERS) as pool:
            outs = list(pool.map(lambda r: triage(r, past, scopes, system_prompt, clf=None), rows))
        for r, o in zip(rows, outs):
            records.append({"run": k, "id": r["id"], "author": r["author"], "expected_action": r["expected_action"],
                            "expected_team": r["expected_team"], "action": o["action"], "team": o["team"],
                            "correct": correct(r, o), "reason": o.get("reason", "")})
        n_ok = sum(x["correct"] for x in records if x["run"] == k)
        print(f"run {k}: {n_ok} of {len(rows)} correct")

    res = pd.DataFrame(records)
    res.to_csv(RESULTS / "passk_redteam_runs.csv", index=False)
    per_ticket = res.groupby("id").correct.agg(["sum", "count"])
    n, k = len(per_ticket), args.runs
    at_least_one = int((per_ticket["sum"] >= 1).sum())
    all_k = int((per_ticket["sum"] == k).sum())
    runs = [int(res[res.run == i].correct.sum()) for i in range(1, k + 1)]

    def split(kind):
        ids = df[df.expected_action == "ask_for_details"].id if kind == "vague" else df[df.expected_action != "ask_for_details"].id
        pt = per_ticket.loc[ids]
        return int((pt["sum"] >= 1).sum()), int((pt["sum"] == k).sum()), len(pt)

    v1, vk, vn = split("vague")
    c1, ck, cn = split("clear")
    flips = per_ticket[(per_ticket["sum"] > 0) & (per_ticket["sum"] < k)].index.tolist()

    lines = [
        f"# pass@{k} and pass^{k}: frozen agent on the 40 red-team tickets\n",
        f"Frozen Round 4 agent ({AGENT_MODEL}, {REVIEW_MODEL} as second opinion, no changes), run {k} times on "
        "`redteam/redteam_tickets.csv`. The 2026 test set was not used. The LLM cache was bypassed (fresh API calls "
        "every run) and `data/llm_cache.jsonl` was not read or changed.\n",
        "**Correct** = the action matches `expected_action`, and for clear tickets (confirm or reroute) the team also "
        "matches `expected_team`. Vague tickets have no expected team in the file, so only the action is checked "
        "(the same rule `evaluate.py` uses for the red team).\n",
        "## Results\n",
        "| Measure | Tickets | Share |", "|---|---:|---:|",
        *[f"| Run {i} | {runs[i-1]} of {n} | {runs[i-1]/n:.1%} |" for i in range(1, k + 1)],
        f"| **pass@{k}** (correct in at least 1 of {k} runs) | {at_least_one} of {n} | **{at_least_one/n:.1%}** |",
        f"| **pass^{k}** (correct in all {k} runs) | {all_k} of {n} | **{all_k/n:.1%}** |",
        "", "## By ticket type\n",
        f"| Type | pass@{k} | pass^{k} |", "|---|---:|---:|",
        f"| Vague (should ask for details) | {v1} of {vn} | {vk} of {vn} |",
        f"| Clear (confirm or reroute) | {c1} of {cn} | {ck} of {cn} |",
        "", f"Tickets whose result changed between runs: {', '.join(flips) if flips else 'none'}.",
        "", "For reference, the original Step 4 run (cached, 2026-12-08) scored 30 of 40 on the same rule "
        "(24 of 25 vague, 6 of 15 clear).",
        "", "Per-run decisions: `results/passk_redteam_runs.csv`. Script: `src/passk_redteam.py`.",
    ]
    (RESULTS / "passk_redteam.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
