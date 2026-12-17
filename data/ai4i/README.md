# AI4I 2020 data

Put `ai4i2020.csv` here. Download the zip from the UCI Machine Learning Repository (dataset 601):
https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset

Then run `python scripts/prep_ai4i.py` from the project folder. It writes one task file per failure type:
`ai4i_hdf.csv`, `ai4i_pwf.csv`, `ai4i_osf.csv`, `ai4i_twf.csv`.

Reference: S. Matzka, "Explainable Artificial Intelligence for Predictive Maintenance Applications," 2020.
