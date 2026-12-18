# CART (depth 4, balanced, + physics features): fold-1 trees

Compare the split thresholds with the true rules: ProcessTemp-AirTemp < 8.6 and RotSpeed < 1380 (HDF); Torque*RotSpeed < 33,423 or > 85,944 (PWF); Torque*ToolWear > 11,000 / 12,000 / 13,000 for Type L / M / H, coded 0 / 1 / 2 (OSF).

## ai4i_hdf

```
|--- ProcessTemp-AirTemp <= 8.7
|   |--- RotSpeed <= 1380.0
|   |   |--- ProcessTemp <= 312.1
|   |   |   |--- Torque*RotSpeed <= 88880.4
|   |   |   |   |--- class: fail
|   |   |   |--- Torque*RotSpeed >  88880.4
|   |   |   |   |--- class: ok
|   |   |--- ProcessTemp >  312.1
|   |   |   |--- class: ok
|   |--- RotSpeed >  1380.0
|   |   |--- class: ok
|--- ProcessTemp-AirTemp >  8.7
|   |--- Torque*RotSpeed <= 12615.7
|   |   |--- class: ok
|   |--- Torque*RotSpeed >  12615.7
|   |   |--- class: ok
```

## ai4i_pwf

```
|--- Torque*RotSpeed <= 86028.5
|   |--- Torque*RotSpeed <= 33354.1
|   |   |--- class: fail
|   |--- Torque*RotSpeed >  33354.1
|   |   |--- ToolWear <= 1.0
|   |   |   |--- class: ok
|   |   |--- ToolWear >  1.0
|   |   |   |--- class: ok
|--- Torque*RotSpeed >  86028.5
|   |--- class: fail
```

## ai4i_osf

```
|--- Torque*ToolWear <= 10998.1
|   |--- class: ok
|--- Torque*ToolWear >  10998.1
|   |--- ToolWear <= 166.5
|   |   |--- class: ok
|   |--- ToolWear >  166.5
|   |   |--- ProcessTemp-AirTemp <= 11.4
|   |   |   |--- Torque*RotSpeed <= 65900.4
|   |   |   |   |--- class: ok
|   |   |   |--- Torque*RotSpeed >  65900.4
|   |   |   |   |--- class: fail
|   |   |--- ProcessTemp-AirTemp >  11.4
|   |   |   |--- Torque*RotSpeed <= 75936.0
|   |   |   |   |--- class: ok
|   |   |   |--- Torque*RotSpeed >  75936.0
|   |   |   |   |--- class: ok
```

