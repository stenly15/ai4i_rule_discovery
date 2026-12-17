#!/usr/bin/env python3
"""Fairer baselines for the AI4I tasks: CART (depth 4) and random forest with balanced class weights,
on the six raw features, and again with the three physics features added.

The standard baselines (run_baselines.py) use no class weights and only the raw features, while SENSE
optimizes balanced accuracy and may build composites (A-B, A*B). This script removes both differences:

  cart4_bal, rf_bal              class_weight="balanced", raw features
  cart4_bal_phys, rf_bal_phys    the same, plus ProcessTemp-AirTemp, Torque*RotSpeed and Torque*ToolWear:
                                 the quantities in the true failure rules, handed to the learner directly
                                 (an upper bound for feature engineering; SENSE has to find them itself)

Writes results/<method>/ai4i_<task>/fold<k>_seed<s>.json (read by analyze.py) and the fold-1 trees of
cart4_bal_phys as text in results/analysis/cart_trees.md, to compare their thresholds with the true rules.

  python scripts/run_fair_baselines.py                 # HDF, PWF, OSF
  python scripts/run_fair_baselines.py --datasets hdf,pwf,osf,twf
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.chdir(Path(__file__).resolve().parent.parent)  # paths below are relative to the project folder

from sensef.data import ds_dirname, load_folds          # noqa: E402
from sensef.metrics import classification_metrics      # noqa: E402
from sensef.results import collect                     # noqa: E402

AI4I_TASKS = {t: f"csv:data/ai4i/ai4i_{t}.csv:failure" for t in ("hdf", "pwf", "osf", "twf")}
DEFAULT_DATASETS = [AI4I_TASKS[t] for t in ("hdf", "pwf", "osf")]
METHODS = ["cart4_bal", "rf_bal", "cart4_bal_phys", "rf_bal_phys"]
PHYSICS = [("ProcessTemp-AirTemp", "ProcessTemp", "-", "AirTemp"),
           ("Torque*RotSpeed", "Torque", "*", "RotSpeed"),
           ("Torque*ToolWear", "Torque", "*", "ToolWear")]


def expand_datasets(text):
    if text.strip() == "all":
        return list(DEFAULT_DATASETS)
    return [AI4I_TASKS.get(d.strip().lower(), d.strip()) for d in text.split(",") if d.strip()]


def with_physics(X, names):
    idx = {n: i for i, n in enumerate(names)}
    cols, new = [X], list(names)
    for name, a, op, b in PHYSICS:
        va, vb = X[:, idx[a]], X[:, idx[b]]
        cols.append((va - vb if op == "-" else va * vb)[:, None])
        new.append(name)
    return np.hstack(cols), new


def tree_size(t):
    tree = t.tree_
    depths, stack = [], [(0, 0)]
    while stack:
        node, d = stack.pop()
        if tree.children_left[node] == -1:
            depths.append(d)
        else:
            stack += [(tree.children_left[node], d + 1), (tree.children_right[node], d + 1)]
    return {"n_rules": len(depths), "n_conditions": int(sum(depths)), "avg_conditions": float(np.mean(depths))}


def fit_predict(method, fold, seed):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.tree import DecisionTreeClassifier
    Xtr, Xte, names = fold.X_train, fold.X_test, list(fold.feature_names)
    if method.endswith("_phys"):
        Xtr, names = with_physics(Xtr, fold.feature_names)
        Xte, _ = with_physics(Xte, fold.feature_names)
    if method.startswith("cart4"):
        m = DecisionTreeClassifier(max_depth=4, class_weight="balanced", random_state=seed).fit(Xtr, fold.y_train)
        cx = tree_size(m)
    else:
        m = RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=seed,
                                   n_jobs=-1).fit(Xtr, fold.y_train)
        cx = {"n_rules": None, "n_conditions": None, "avg_conditions": None}
    return m, names, m.predict(Xte), cx


def main(argv=None):
    from sklearn.tree import export_text
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--datasets", default="all", help="hdf, pwf, osf, twf or 'all' (= hdf,pwf,osf)")
    p.add_argument("--seeds", default="0")
    p.add_argument("--out", default="results")
    a = p.parse_args(argv)
    seeds = [int(s) for s in a.seeds.split(",")]
    trees = ["# CART (depth 4, balanced, + physics features): fold-1 trees", "",
             "Compare the split thresholds with the true rules: ProcessTemp-AirTemp < 8.6 and RotSpeed < 1380 (HDF); "
             "Torque*RotSpeed < 33,423 or > 85,944 (PWF); Torque*ToolWear > 11,000 / 12,000 / 13,000 for "
             "Type L / M / H, coded 0 / 1 / 2 (OSF).", ""]
    for method in METHODS:
        t0 = time.time()
        vdir = Path(a.out) / method
        for ds in expand_datasets(a.datasets):
            for f in load_folds(ds):
                for s in seeds:
                    out = vdir / ds_dirname(ds) / f"fold{f.fold}_seed{s}.json"
                    need_tree = method == "cart4_bal_phys" and f.fold == 1 and s == seeds[0]
                    if out.exists() and not need_tree:
                        continue
                    m, names, pred, cx = fit_predict(method, f, s)
                    if need_tree:
                        trees += [f"## {ds_dirname(ds)}", "", "```",
                                  export_text(m, feature_names=names, class_names=list(f.class_names),
                                              decimals=1).rstrip(), "```", ""]
                    if out.exists():
                        continue
                    res = {"dataset": f.dataset, "fold": f.fold, "seed": s, "method": method,
                           "test": classification_metrics(f.y_test, np.asarray(pred, int)), **cx}
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
        df = collect(vdir)
        df.to_csv(vdir / "runs.csv", index=False)
        print(f"{method}: {len(df)} runs, {time.time() - t0:.0f}s")
        print(df.groupby("dataset")[["test_ba", "test_acc", "n_rules"]].mean().round(3).to_string(), "\n")
    adir = Path(a.out) / "analysis"
    adir.mkdir(parents=True, exist_ok=True)
    (adir / "cart_trees.md").write_text("\n".join(trees) + "\n", encoding="utf-8")
    print(f"Fold-1 trees written to {adir / 'cart_trees.md'}. Now run: python scripts/analyze.py")


if __name__ == "__main__":
    main()
