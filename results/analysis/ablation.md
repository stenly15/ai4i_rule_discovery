# Ablations on matched runs

Each ablation is compared with its full method only on the runs both have (same dataset, fold and seed). Balanced accuracy on the test folds; number of rules in brackets. Positive difference = the ablation is better.

## SENSE-F, no LLM vs SENSE-F: LLM replaced by random rule proposals (fuzzy)
Matched runs: 15 (seeds [0])

| Dataset | SENSE-F | SENSE-F, no LLM | Difference |
|---|---|---|---|
| ai4i_hdf | 0.992 (1.2) | 0.982 (2.8) | -0.010 |
| ai4i_osf | 0.992 (1.2) | 0.980 (2.8) | -0.012 |
| ai4i_pwf | 0.978 (2.4) | 0.927 (3.2) | -0.050 |
| Mean | 0.987 (1.6) | 0.963 (2.9) | -0.024 |

- Runs where the ablation is better / equal / worse: 4 / 1 / 10; Wilcoxon over runs p = 0.0098 (runs share datasets, so treat as secondary)
- Only 3 datasets: no test over datasets yet (needs at least 5).

## SENSE crisp, no LLM vs SENSE (crisp): LLM replaced by random rule proposals (crisp)
Matched runs: 15 (seeds [0])

| Dataset | SENSE (crisp) | SENSE crisp, no LLM | Difference |
|---|---|---|---|
| ai4i_hdf | 0.989 (2.0) | 0.987 (2.6) | -0.003 |
| ai4i_osf | 0.996 (1.4) | 0.973 (2.0) | -0.023 |
| ai4i_pwf | 0.990 (2.2) | 0.953 (2.4) | -0.036 |
| Mean | 0.992 (1.9) | 0.971 (2.3) | -0.021 |

- Runs where the ablation is better / equal / worse: 1 / 2 / 12; Wilcoxon over runs p = 0.0029 (runs share datasets, so treat as secondary)
- Only 3 datasets: no test over datasets yet (needs at least 5).

## SENSE crisp, names hidden vs SENSE (crisp): feature and class names hidden from the LLM (crisp)
Matched runs: 15 (seeds [0])

| Dataset | SENSE (crisp) | SENSE crisp, names hidden | Difference |
|---|---|---|---|
| ai4i_hdf | 0.989 (2.0) | 0.988 (2.4) | -0.002 |
| ai4i_osf | 0.996 (1.4) | 0.996 (1.0) | -0.000 |
| ai4i_pwf | 0.990 (2.2) | 0.981 (2.0) | -0.008 |
| Mean | 0.992 (1.9) | 0.988 (1.8) | -0.003 |

- Runs where the ablation is better / equal / worse: 4 / 4 / 7; Wilcoxon over runs p = 0.6085 (runs share datasets, so treat as secondary)
- Only 3 datasets: no test over datasets yet (needs at least 5).

