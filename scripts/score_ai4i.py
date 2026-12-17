"""Score how well SENSE recovers the known AI4I failure rules.

For every run in results/<variant>/ai4i_<task>/fold*_seed*.json this script takes the rules that
predict "fail" (and one-condition rules for "ok", read with the opposite direction, since "x > t THEN ok"
draws the same boundary as "x < t THEN fail"), turns each condition into (feature, direction, threshold
in original units) and checks it against the true rule of that failure type:

  structure   share of the true conditions that some learned "fail" rule uses with the right
              feature (composites in either order) and the right direction
  thr_error   relative error |t - t*| / |t*| of the learned threshold for each matched condition
              (fuzzy terms: the point where LOW or HIGH reaches membership 0.5)

Writes <results>/analysis/rule_recovery.md and rule_recovery.csv.

Run:  python scripts/score_ai4i.py
"""
import argparse
import json
import math
import os
from pathlib import Path

import pandas as pd

TWO_PI_60 = 2 * math.pi / 60
# true conditions per task: (feature, direction, threshold or tuple of thresholds)
TRUTH = {
    "ai4i_hdf": [("ProcessTemp-AirTemp", "<", 8.6), ("RotSpeed", "<", 1380.0)],
    "ai4i_pwf": [("RotSpeed*Torque", "<", 3500 / TWO_PI_60), ("RotSpeed*Torque", ">", 9000 / TWO_PI_60)],
    "ai4i_osf": [("Torque*ToolWear", ">", (11000.0, 12000.0, 13000.0))],
    "ai4i_twf": [("ToolWear", ">", 200.0)],
}
OPS = "-/+*"


def canon(feature, direction, thr):
    """Normalize a condition so that equivalent forms compare equal."""
    for op in OPS:
        i = feature.find(op, 1)
        if i > 0:
            a, b = feature[:i], feature[i + 1:]
            if op in "*+":
                a, b = sorted([a, b])
                return f"{a}{op}{b}", direction, thr
            if op == "-" and a > b:  # B-A < t  <=>  A-B > -t
                flip = {"<": ">", ">": "<"}.get(direction, direction)
                return f"{b}-{a}", flip, (-thr if thr is not None else None)
            return f"{a}{op}{b}", direction, thr
    return feature, direction, thr


def canon_truth(f, d, t):
    f2, d2, _ = canon(f, d, None)
    if isinstance(t, tuple):
        return f2, d2, t
    flipped = d2 != d
    return f2, d2, (-t if flipped else t)


def conditions(run):
    """(feature, direction, threshold) for each condition of each rule that predicts 'fail', plus the
    flipped condition of each one-condition rule that predicts 'ok' (the same boundary seen from the
    other side)."""
    out = []
    parts = run.get("partitions", {})
    flip = {"<": ">", ">": "<"}
    for r in run["rules"]:
        if r["class"] == "fail":
            sign = False
        elif r["class"] == "ok" and len(r["conds"]) == 1:
            sign = True
        else:
            continue
        rule = []
        for c in r["conds"]:
            if "op" in c:
                f, d, t = c["feature"], c["op"], c["thr_original"]
            else:
                p = parts.get(c["feature"], {}).get("original")
                if not p or c["term"] == "MEDIUM":
                    f, d, t = c["feature"], None, None
                elif c["term"] == "LOW":
                    f, d, t = c["feature"], "<", (p[0] + p[1]) / 2
                else:
                    f, d, t = c["feature"], ">", (p[1] + p[2]) / 2
            if sign and d is not None:
                d = flip[d]
            rule.append(canon(f, d, t))
        out.append(rule)
    return out


def score(run, task):
    truth = [canon_truth(*t) for t in TRUTH[task]]
    rules = conditions(run)
    found, errs = 0, []
    for f, d, t in truth:
        best = None
        for rule in rules:
            for g, e, u in rule:
                if g == f and e == d and u is not None:
                    tt = min(t, key=lambda v: abs(u - v)) if isinstance(t, tuple) else t
                    err = abs(u - tt) / abs(tt)
                    best = err if best is None else min(best, err)
        if best is not None:
            found += 1
            errs.append(best)
    return found / len(truth), (sum(errs) / len(errs) if errs else float("nan"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    a = ap.parse_args()
    os.chdir(Path(__file__).resolve().parent.parent)  # paths are relative to the project folder
    root = Path(a.results)
    rows = []
    for p in sorted(root.glob("*/ai4i_*/fold*_seed*.json")):
        task, variant = p.parent.name, p.parent.parent.name
        if task not in TRUTH:
            continue
        run = json.loads(p.read_text(encoding="utf-8"))
        if "rules" not in run:  # baselines
            continue
        s, e = score(run, task)
        rows.append({"variant": variant, "task": task, "run": p.stem, "structure": s, "thr_error": e,
                     "test_ba": run["test"]["balanced_accuracy"], "rules": run.get("n_rules"),
                     "runtime_s": run.get("runtime_s")})
    if not rows:
        raise SystemExit(f"no SENSE runs on ai4i_* tasks under {root}")
    df = pd.DataFrame(rows)
    out = root / "analysis"
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "rule_recovery_runs.csv", index=False)
    g = (df.groupby(["task", "variant"])
         .agg(runs=("run", "count"), test_ba=("test_ba", "mean"), rules=("rules", "mean"),
              structure=("structure", "mean"), full_recovery=("structure", lambda s: (s == 1).mean()),
              thr_error=("thr_error", "mean"), runtime_min=("runtime_s", lambda s: s.mean() / 60))
         .reset_index())
    g.round(4).to_csv(out / "rule_recovery.csv", index=False)
    L = ["# Rule recovery on AI4I", "",
         "structure = share of the true conditions found (right feature and direction) in a rule that predicts "
         "fail, or in a one-condition rule for ok read the other way round; full = share of runs that found all of them; thr. error = mean relative error of the matched "
         "thresholds. Means over folds.", "",
         "| Task | Variant | Runs | Test BA | Rules | Structure | Full | Thr. error | Minutes/run |",
         "|---|---|---|---|---|---|---|---|---|"]
    for _, r in g.iterrows():
        L.append(f"| {r.task} | {r.variant} | {r.runs} | {r.test_ba:.3f} | {r.rules:.1f} | {r.structure:.2f} | "
                 f"{r.full_recovery:.2f} | {r.thr_error:.3f} | {r.runtime_min:.1f} |")
    L += ["", "True rules:"]
    for t, conds in TRUTH.items():
        L.append(f"- {t}: " + "; ".join(f"{f} {d} {v if isinstance(v, tuple) else round(v, 1)}" for f, d, v in conds))
    (out / "rule_recovery.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
