| Dataset | SENSE-F | SENSE (crisp) | SENSE-F, no LLM | SENSE crisp, no LLM | Chi | RIPPER | CART (depth 4) | Random forest | CART (depth 4, balanced) | Random forest (balanced) | CART (balanced, + physics features) | Random forest (balanced, + physics features) | Majority | SENSE crisp, names hidden |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ai4i_hdf | 0.992 (1.2) | 0.989 (2.0) | 0.982 (2.8) | 0.987 (2.6) | 0.876 (222.6) | 0.790 (13.2) | 0.665 (9.0) | 0.852 | 0.971 (6.4) | 0.956 | 0.986 (6.0) | 0.991 | 0.500 (0.0) | 0.988 (2.4) |
| ai4i_osf | 0.992 (1.2) | 0.996 (1.4) | 0.980 (2.8) | 0.973 (2.0) | 0.913 (221.8) | 0.785 (12.2) | 0.857 (14.0) | 0.842 | 0.922 (9.4) | 0.898 | 0.984 (5.8) | 1.000 | 0.500 (0.0) | 0.996 (1.0) |
| ai4i_pwf | 0.978 (2.4) | 0.990 (2.2) | 0.927 (3.2) | 0.953 (2.4) | 0.944 (222.6) | 0.500 (2.2) | 0.868 (11.8) | 0.863 | 0.921 (11.8) | 0.894 | 0.995 (4.0) | 0.984 | 0.500 (0.0) | 0.981 (2.0) |
| Mean | 0.987 (1.6) | 0.992 (1.9) | 0.963 (2.9) | 0.971 (2.3) | 0.911 (222.3) | 0.691 (9.2) | 0.796 (11.6) | 0.852 | 0.938 (9.2) | 0.916 | 0.988 (5.3) | 0.992 | 0.500 (0.0) | 0.988 (1.8) |
| Avg. rank | 2.67 | 2.33 | - | - | 6.00 | 9.67 | 8.67 | 8.67 | 5.33 | 6.67 | 3.00 | 2.00 | - | - |
Balanced accuracy on the test folds (mean over folds and seeds); number of rules in brackets. Average rank over the 3 datasets where every main method has results (1 = best); ablations (compared with their full method in ablation.md) and the majority baseline have no rank.
