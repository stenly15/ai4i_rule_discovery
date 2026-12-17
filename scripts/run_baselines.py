#!/usr/bin/env python3
"""Run the baselines on the same outer folds as SENSE-F (AI4I tasks).

  python scripts/run_baselines.py                      # HDF, PWF, OSF
  python scripts/run_baselines.py --datasets hdf,pwf,osf,twf

Methods: chi (fuzzy rules), ripper, cart4 (depth-4 tree), rf (random forest), majority.
Results: results/<method>/ai4i_<task>/fold<k>_seed<s>.json and results/<method>/runs.csv.
"""
from __future__ import annotations

import argparse
import os
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.chdir(Path(__file__).resolve().parent.parent)  # paths below are relative to the project folder

from sensef.baselines import METHODS, run_baseline    # noqa: E402
from sensef.data import ds_dirname, load_folds         # noqa: E402
from sensef.results import collect                     # noqa: E402

# AI4I 2020 tasks (made by scripts/prep_ai4i.py). Short names hdf, pwf, osf, twf are accepted.
AI4I_TASKS = {t: f"csv:data/ai4i/ai4i_{t}.csv:failure" for t in ("hdf", "pwf", "osf", "twf")}
DEFAULT_DATASETS = [AI4I_TASKS[t] for t in ("hdf", "pwf", "osf")]


def expand_datasets(text):
    """'all' -> HDF, PWF, OSF; short names (hdf, twf, ...) -> their CSV specs; other specs unchanged."""
    if text.strip() == "all":
        return list(DEFAULT_DATASETS)
    return [AI4I_TASKS.get(d.strip().lower(), d.strip()) for d in text.split(",") if d.strip()]


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--datasets", default="all")
    p.add_argument("--data-dir", default="data/keel")
    p.add_argument("--n-folds", type=int, default=5)
    p.add_argument("--methods", default="chi,ripper,cart4,rf,majority")
    p.add_argument("--seeds", default="0")
    p.add_argument("--out", default="results")
    a = p.parse_args(argv)
    datasets = expand_datasets(a.datasets)
    methods = [m.strip() for m in a.methods.split(",")]
    for m in methods:
        if m not in METHODS:
            raise SystemExit(f"unknown method {m}; choose from {sorted(METHODS)}")
    seeds = [int(s) for s in a.seeds.split(",")]
    for m in methods:
        t0 = time.time()
        vdir = Path(a.out) / m
        for ds in datasets:
            for f in load_folds(ds, a.data_dir, a.n_folds):
                for s in seeds:
                    if m in ("chi", "majority") and s != seeds[0]:
                        continue     # deterministic: one seed is enough
                    out = vdir / ds_dirname(ds) / f"fold{f.fold}_seed{s}.json"
                    if out.exists():
                        continue
                    res = run_baseline(m, f, seed=s)
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
        df = collect(vdir)
        df.to_csv(vdir / "runs.csv", index=False)
        print(f"{m}: {len(df)} runs, {time.time() - t0:.0f}s")
        print(df.groupby("dataset")[["test_ba", "test_acc", "n_rules"]].mean().round(3).to_string(), "\n")


if __name__ == "__main__":
    main()
