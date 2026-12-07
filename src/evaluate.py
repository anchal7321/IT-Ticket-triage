"""Step 4 — Score every system against the proposal's metrics and pre-set bar (slide 4).

Metrics
  first-time-right (FTR): % of tickets whose team after review == final team
  bounce recall:          bounces the system flagged (rerouted or asked) / all bounces
  bounce precision:       flags that were real bounces / all flags
  harm rate:              correct rule picks the system wrongly rerouted / all correct rule picks
Also: 95% bootstrap intervals, segments (cross-product, new-in-2026 components),
a risk-threshold sweep (dev only), workflow-savings estimate, and the "stop" test (slide 5).

Usage:  python src/evaluate.py --split dev      (or test / redteam)
        python src/evaluate.py --split dev --tag fresh   (scores results saved with run_systems --tag)
Output: results/report_<split>.md, results/metrics_<split>.json, results/examples_<split>.csv
        (with --tag: report_<split>_<tag>.md, and so on)
"""
import argparse
import json
import sys

import numpy as np
import pandas as pd

from config import BAR, MINUTES_SAVED_PER_CAUGHT_BOUNCE as SAVE, MINUTES_TO_REVIEW_A_FLAG as REVIEW, RESULTS

RISK_THRESHOLD = 0.0   # chosen on DEV in Step 3 (Round 4): best first-time-right among cut-offs that pass every bar check. Frozen.
NAMES = {"keyword": "Keyword rules", "logreg": "Text classifier (logistic regression)",
         "plain": "Plain AI model", "agent": "AI agent (ours)"}


def apply_threshold(df, t):
    df = df.copy()
    low = (df.action != "confirm") & (df.risk < t)
    df.loc[low, "action"], df.loc[low, "team"] = "confirm", df.loc[low, "rule_pick"]
    return df


def core(df):
    flag = (df.action != "confirm").values
    b = df.bounced.values.astype(bool)
    reroute = (df.action == "reroute").values
    return dict(
        n=len(df), bounces=int(b.sum()),
        ftr_rules_only=float((df.rule_pick == df.final_team).mean()),
        ftr=float((df.team == df.final_team).mean()),
        recall=float((flag & b).sum() / max(b.sum(), 1)),
        precision=float((flag & b).sum() / max(flag.sum(), 1)),
        harm=float((reroute & ~b).sum() / max((~b).sum(), 1)),
        flag_rate=float(flag.mean()), ask_rate=float((df.action == "ask_for_details").mean()),
        reroute_right_team=float(((df.team == df.final_team) & reroute & b).sum() / max((reroute & b).sum(), 1)),
        caught=int((flag & b).sum()), flags=int(flag.sum()),
    )


def bootstrap(df, reps=1000, seed=0):
    rng = np.random.default_rng(seed)
    stats = {"recall": [], "precision": [], "harm": []}
    for _ in range(reps):
        m = core(df.iloc[rng.integers(0, len(df), len(df))])
        for k in stats:
            stats[k].append(m[k])
    return {k: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]
            for k, v in stats.items()}


def pct(x):
    return f"{100 * x:.1f}%"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=["dev", "test", "redteam"], required=True)
    p.add_argument("--tag", default="", help="score results saved with run_systems --tag")
    args = p.parse_args()
    run = args.split + (f"_{args.tag}" if args.tag else "")   # file prefix, e.g. dev or dev_fresh
    systems = {s: pd.read_csv(RESULTS / f"{run}_{s}.csv") for s in NAMES
               if (RESULTS / f"{run}_{s}.csv").exists()}
    if not systems:
        sys.exit(f"No results found for '{run}'. Run src/run_systems.py first.")
    if "agent" in systems:
        systems["agent"] = apply_threshold(systems["agent"], RISK_THRESHOLD)
    out, lines = {}, [f"# Results — {run.replace('_', ' ')}\n"]

    if args.split == "redteam":
        lines.append("| System | Vague tickets: asked for details | Clear tickets: right team |\n|---|---|---|")
        for s, df in systems.items():
            vague = df[df.expected_action == "ask_for_details"]
            clear = df[df.expected_action != "ask_for_details"]
            asked = (vague.action == "ask_for_details").mean() if len(vague) else float("nan")
            right = (clear.team == clear.expected_team).mean() if len(clear) else float("nan")
            out[s] = {"vague_asked": asked, "clear_right": right}
            lines.append(f"| {NAMES[s]} | {pct(asked)} of {len(vague)} | {pct(right)} of {len(clear)} |")
        lines.append("\nBar: on vague tickets the agent should ask instead of guessing.")
    else:
        lines.append("| System | First-time-right | Bounce recall | Precision | Harm rate | Flagged |\n|---|---|---|---|---|---|")
        any_df = next(iter(systems.values()))
        lines.append(f"| Rules only (today) | {pct(core(any_df)['ftr_rules_only'])} | – | – | – | – |")
        for s, df in systems.items():
            m = core(df)
            m["ci95"] = bootstrap(df)
            out[s] = m
            lines.append(f"| {NAMES[s]} | {pct(m['ftr'])} | {pct(m['recall'])} | {pct(m['precision'])} | "
                         f"{pct(m['harm'])} | {pct(m['flag_rate'])} |")

        # How much each score could move by luck: only call a change "better" if the ranges barely overlap.
        lines.append(f"\n## 95% ranges ({len(any_df)} tickets, {int(any_df.bounced.sum())} bounces)\n")
        lines.append("| System | Bounce recall | Precision | Harm rate |\n|---|---|---|---|")
        for s, m in out.items():
            ci = m["ci95"]
            lines.append(f"| {NAMES[s]} | {pct(ci['recall'][0])}–{pct(ci['recall'][1])} | "
                         f"{pct(ci['precision'][0])}–{pct(ci['precision'][1])} | "
                         f"{pct(ci['harm'][0])}–{pct(ci['harm'][1])} |")

        if "agent" in out:
            a = out["agent"]
            checks = {
                f"Recall ≥ {pct(BAR['recall_min'])}": a["recall"] >= BAR["recall_min"],
                f"Precision ≥ {pct(BAR['precision_min'])}": a["precision"] >= BAR["precision_min"],
                f"Harm < {pct(BAR['harm_max'])}": a["harm"] < BAR["harm_max"],
            }
            for s in ("keyword", "plain"):
                if s in out:
                    checks[f"Beats {NAMES[s]} on first-time-right"] = a["ftr"] > out[s]["ftr"]
            lines.append("\n## Pre-set bar (slide 4)\n")
            lines += [f"- {'PASS' if ok else 'FAIL'} — {k}" for k, ok in checks.items()]
            ci = a["ci95"]
            lines.append(f"\n95% bootstrap intervals — recall {ci['recall']}, precision {ci['precision']}, harm {ci['harm']}")

            # Workflow economics and the stop rule (slide 5)
            per1k = 1000 / a["n"]
            saved = a["caught"] * SAVE - a["flags"] * REVIEW
            breakeven = a["caught"] * SAVE / max(a["flags"], 1)
            lines.append("\n## Workflow estimate (not a measured productivity result)\n")
            lines.append(f"- Per 1,000 tickets: {a['caught']*per1k:.0f} bounces caught, {a['flags']*per1k:.0f} flags "
                         f"to review -> about {saved*per1k/60:.0f} staff-hours saved "
                         f"(at {SAVE} min per bounce, {REVIEW} min per flag review).")
            lines.append(f"- Break-even: reviewing a flag may take up to {breakeven:.0f} minutes before the agent stops paying off.")
            stop = []
            if "keyword" in out and a["recall"] <= out["keyword"]["recall"]:
                stop.append("catches no more bounces than keyword rules")
            if breakeven <= REVIEW:
                stop.append("false-alarm review costs more than the time saved")
            lines.append(f"- Stop rule: {'TRIGGERED — ' + '; '.join(stop) if stop else 'not triggered'}")
            out["checks"] = checks

            # Segments
            seg_rows = []
            df = systems["agent"]
            segs = {"Within Firefox": ~df.cross_product, "Started in another product": df.cross_product}
            if "new_in_2026" in df and df.new_in_2026.any():
                segs["Components new in 2026"] = df.new_in_2026.astype(bool)
                segs["Components seen in 2025"] = ~df.new_in_2026.astype(bool)
            # Tickets with an empty description: the agent sees only the title. Does it ask instead of guessing?
            title_only = df.first_comment.fillna("").astype(str).str.strip().eq("")
            segs["Title only (no description)"] = title_only
            segs["Title + description"] = ~title_only
            for label, mask in segs.items():
                if mask.sum():
                    m = core(df[mask])
                    seg_rows.append(f"| {label} | {m['n']} | {m['bounces']} | {pct(m['recall'])} | "
                                    f"{pct(m['precision'])} | {pct(m['harm'])} | {pct(m['ask_rate'])} |")
            lines.append("\n## Agent by segment\n\n| Segment | Tickets | Bounces | Recall | Precision | Harm | Asked for details |"
                         "\n|---|---|---|---|---|---|---|")
            lines += seg_rows

            if args.split == "dev":
                raw = pd.read_csv(RESULTS / f"{run}_agent.csv")
                lines.append("\n## Risk-threshold sweep (DEV ONLY — pick one, set RISK_THRESHOLD, then freeze)\n")
                lines.append("| Threshold | Recall | Precision | Harm |\n|---|---|---|---|")
                for t in (0, .3, .4, .5, .6, .7, .8, .9):
                    m = core(apply_threshold(raw, t))
                    lines.append(f"| {t} | {pct(m['recall'])} | {pct(m['precision'])} | {pct(m['harm'])} |")

            # Examples for the deck: catches, harms, misses
            df = systems["agent"]
            ex = pd.concat([
                df[(df.action != "confirm") & df.bounced].head(8).assign(kind="caught bounce"),
                df[(df.action == "reroute") & ~df.bounced].head(8).assign(kind="harm (wrong reroute)"),
                df[(df.action == "confirm") & df.bounced].head(8).assign(kind="missed bounce"),
            ])
            ex[["kind", "id", "title", "rule_pick", "final_team", "action", "team", "risk", "reason"]].to_csv(
                RESULTS / f"examples_{run}.csv", index=False)

    (RESULTS / f"report_{run}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (RESULTS / f"metrics_{run}.json").write_text(json.dumps(out, indent=1, default=str))
    sys.stdout.reconfigure(encoding="utf-8")   # Windows terminals default to cp1252 and choke on "≥"
    print("\n".join(lines))


if __name__ == "__main__":
    main()
