"""Make the AI4I 2020 task files for SENSE-F.

Input : data/ai4i/ai4i2020.csv  (from the UCI Machine Learning Repository, dataset 601)
Output: data/ai4i/ai4i_hdf.csv, ai4i_pwf.csv, ai4i_osf.csv, ai4i_twf.csv

Each task is binary: class "fail" if that failure type occurred, else "ok" (all other rows,
including other failure types). Features (same in every task):
  Type        product quality variant L/M/H coded 0/1/2
  AirTemp     air temperature [K]
  ProcessTemp process temperature [K]
  RotSpeed    rotational speed [rpm]
  Torque      torque [Nm]
  ToolWear    tool wear [min]

Run:  python scripts/prep_ai4i.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "ai4i" / "ai4i2020.csv"
RENAME = {
    "Air temperature [K]": "AirTemp",
    "Process temperature [K]": "ProcessTemp",
    "Rotational speed [rpm]": "RotSpeed",
    "Torque [Nm]": "Torque",
    "Tool wear [min]": "ToolWear",
}
FEATURES = ["Type", "AirTemp", "ProcessTemp", "RotSpeed", "Torque", "ToolWear"]
TASKS = ["HDF", "PWF", "OSF", "TWF"]


def main():
    if not SRC.exists():
        raise SystemExit(f"Put the UCI file at {SRC} first (unzip the download; the file is ai4i2020.csv).")
    df = pd.read_csv(SRC)
    missing = [c for c in list(RENAME) + ["Type"] + TASKS if c not in df.columns]
    if missing:
        raise SystemExit(f"Columns not found in {SRC.name}: {missing}. Columns there: {list(df.columns)}")
    df = df.rename(columns=RENAME)
    df["Type"] = df["Type"].map({"L": 0, "M": 1, "H": 2})
    print(f"{len(df)} rows; product types L/M/H = {df['Type'].value_counts().sort_index().tolist()}")
    for t in TASKS:
        out = df[FEATURES].copy()
        out["failure"] = df[t].map({1: "fail", 0: "ok"})
        path = SRC.parent / f"ai4i_{t.lower()}.csv"
        out.to_csv(path, index=False)
        n = int((out["failure"] == "fail").sum())
        print(f"{path.name}: {n} fail / {len(out) - n} ok")


if __name__ == "__main__":
    main()
