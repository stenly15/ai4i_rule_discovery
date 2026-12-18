# Rule recovery on AI4I

structure = share of the true conditions found (right feature and direction) in a rule that predicts fail, or in a one-condition rule for ok read the other way round; full = share of runs that found all of them; thr. error = mean relative error of the matched thresholds. Means over folds.

| Task | Variant | Runs | Test BA | Rules | Structure | Full | Thr. error | Minutes/run |
|---|---|---|---|---|---|---|---|---|
| ai4i_hdf | crisp_llm | 5 | 0.989 | 2.0 | 0.90 | 0.80 | 0.044 | 0.8 |
| ai4i_hdf | crisp_llm_anon | 5 | 0.988 | 2.4 | 0.70 | 0.40 | 0.022 | 0.7 |
| ai4i_hdf | crisp_random | 5 | 0.987 | 2.6 | 0.70 | 0.40 | 0.038 | 0.2 |
| ai4i_hdf | sensef_llm | 5 | 0.992 | 1.2 | 0.80 | 0.60 | 0.017 | 0.9 |
| ai4i_hdf | sensef_random | 5 | 0.982 | 2.8 | 0.40 | 0.00 | 0.286 | 0.2 |
| ai4i_osf | crisp_llm | 5 | 0.996 | 1.4 | 1.00 | 1.00 | 0.035 | 0.5 |
| ai4i_osf | crisp_llm_anon | 5 | 0.996 | 1.0 | 1.00 | 1.00 | 0.033 | 0.4 |
| ai4i_osf | crisp_random | 5 | 0.973 | 2.0 | 0.60 | 0.60 | 0.098 | 0.1 |
| ai4i_osf | sensef_llm | 5 | 0.992 | 1.2 | 1.00 | 1.00 | 0.071 | 0.5 |
| ai4i_osf | sensef_random | 5 | 0.980 | 2.8 | 0.80 | 0.80 | 0.029 | 0.2 |
| ai4i_pwf | crisp_llm | 5 | 0.990 | 2.2 | 0.90 | 0.80 | 0.089 | 0.7 |
| ai4i_pwf | crisp_llm_anon | 5 | 0.981 | 2.0 | 0.50 | 0.00 | 0.045 | 0.8 |
| ai4i_pwf | crisp_random | 5 | 0.953 | 2.4 | 0.20 | 0.00 | 0.045 | 0.1 |
| ai4i_pwf | sensef_llm | 5 | 0.978 | 2.4 | 0.50 | 0.00 | 0.037 | 0.9 |
| ai4i_pwf | sensef_random | 5 | 0.927 | 3.2 | 0.00 | 0.00 | nan | 0.2 |

True rules:
- ai4i_hdf: ProcessTemp-AirTemp < 8.6; RotSpeed < 1380.0
- ai4i_pwf: RotSpeed*Torque < 33422.5; RotSpeed*Torque > 85943.7
- ai4i_osf: Torque*ToolWear > (11000.0, 12000.0, 13000.0)
- ai4i_twf: ToolWear > 200.0
