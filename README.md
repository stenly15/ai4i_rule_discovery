# Recovering machine-failure rules from sensor data (AI4I 2020)

Data Science final project. Question: **from the sensor records alone, can an LLM-guided rule learner
rediscover the physical rules that cause machine failures?** The AI4I 2020 predictive-maintenance data
(UCI dataset 601, 10,000 milling cycles) were generated from published failure rules, so unlike on
ordinary benchmarks we know the right answer and can check every learned rule against it.

The rule learner is SENSE-F, built in the AI course project (an LLM proposes linguistic rules, CMA-ES fits
them, a validation gate keeps only rules that help). This project uses it as its method and adds:

- **A ground-truth evaluation**: `score_ai4i.py` compares each learned rule with the true failure rule
  (right feature, right direction, threshold error), not only accuracy.
- **Product features** `A*B` (power ~ torque x speed; overstrain = tool wear x torque), which the
  physics needs. On by default here; `--no-products` turns them off.
- **Data preparation** for AI4I: one yes/no task per failure type.
- **Questions specific to this data**: does the LLM use domain knowledge from the feature names
  (names hidden vs shown), and does it beat random rule proposals and standard learners
  (decision tree, RIPPER, Chi fuzzy rules, random forest) at finding the true rules?

## The true failure rules (used only for scoring; never shown to the LLM)

| Task | Failure | True rule |
|---|---|---|
| HDF | heat dissipation | ProcessTemp - AirTemp < 8.6 K and RotSpeed < 1380 rpm |
| PWF | power | Torque x RotSpeed x 2pi/60 < 3500 W or > 9000 W |
| OSF | overstrain | ToolWear x Torque > 11,000 / 12,000 / 13,000 min Nm for product type L / M / H |
| TWF | tool wear | ToolWear between 200 and 240 min (partly random; optional task) |

The briefs in `briefs/ai4i_*.json` describe the machine and its features to the LLM without naming the
dataset, so the LLM cannot simply recall the published rules.

## Install

```powershell
pip install -r requirements.txt
```

## LLM setup

Copy your `.env` file from the AI project folder (`sense_f\.env`) into this folder, or copy
`.env.example` to `.env` and fill it in. Never share or commit `.env`. Check it with:

```powershell
python scripts/check_llm.py
```

## Data

Download the zip from https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset,
unzip it and put `ai4i2020.csv` in `data\ai4i\`. Then:

```powershell
python scripts/prep_ai4i.py
```

It writes `data\ai4i\ai4i_hdf.csv`, `ai4i_pwf.csv`, `ai4i_osf.csv` and `ai4i_twf.csv` (target `failure`:
fail / ok) and prints how many failures each has.

## Run

Everything, in order (each step skips finished runs, so you can stop and start again):

```powershell
powershell -ExecutionPolicy Bypass -File .\run_all.ps1
```

Or step by step, from this folder:

```powershell
python scripts/run_sensef.py --dry-run                                         # prompts + budget, no LLM calls
python scripts/run_sensef.py --mode fuzzy --workers 3 --quiet                  # SENSE-F (LLM)
python scripts/run_sensef.py --mode crisp --workers 3 --quiet                  # crisp SENSE (LLM)
python scripts/run_sensef.py --mode crisp --anonymize --workers 3 --quiet      # names hidden from the LLM
python scripts/run_sensef.py --mode fuzzy --proposer random --workers 3 --quiet   # no LLM
python scripts/run_sensef.py --mode crisp --proposer random --workers 3 --quiet   # no LLM
python scripts/run_baselines.py                                                # CART, RIPPER, Chi, RF, majority
python scripts/analyze.py
python scripts/score_ai4i.py
```

By default this runs HDF, PWF and OSF, 5 stratified folds, seed 0. Add the tool-wear task with
`--datasets hdf,pwf,osf,twf` on every run command. Only the first three run commands call the LLM
(45 runs).

## Outputs (`results\analysis\`)

| File | What it shows |
|---|---|
| `rule_recovery.md` / `.csv` | per task and method: share of true conditions found, how often the whole rule was found, threshold error, test balanced accuracy, rules, runtime |
| `rule_recovery_runs.csv` | the same per run |
| `main_table.md` | balanced accuracy (and number of rules) per task and method |
| `ablation.md` | LLM vs random proposals, names shown vs hidden, on the same folds |
| `rules.md` | the learned rule bases (fold 1), next to the true rules |
| `llm_usage.csv` | LLM calls, tokens and cost |

## Files

```
sensef/            the SENSE-F method (same code as the AI course project, with product features)
scripts/prep_ai4i.py     AI4I -> one task file per failure type
scripts/run_sensef.py    SENSE-F / crisp SENSE runs
scripts/run_baselines.py CART, RIPPER, Chi, random forest, majority class
scripts/analyze.py       tables, statistics, figures
scripts/score_ai4i.py    rule recovery against the true rules
scripts/check_llm.py     one tiny request to test the LLM settings
briefs/            feature descriptions for the LLM (and the true rules, for scoring only)
tests/             python -m pytest -q tests
run_all.ps1        the whole experiment on Windows
```
