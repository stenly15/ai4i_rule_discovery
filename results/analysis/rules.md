# Final rule bases (fold 1, seed 0)

## ai4i_hdf
True rules:
    IF ProcessTemp - AirTemp < 8.6 K AND RotSpeed < 1380 rpm THEN fail
SENSE-F (test balanced accuracy 0.996):
    IF AirTemp-ProcessTemp is HIGH AND RotSpeed is LOW THEN fail (CF 0.97)   [AirTemp-ProcessTemp HIGH = starts at -9.13, fully from -8.46; RotSpeed LOW = fully up to 1363, gone by 1449]
    ELSE ok
  LLM's reasons:
    - A small temperature gap between process and air, together with slow rotation, means poor heat removal, which matches the missed failures.
SENSE (crisp) (test balanced accuracy 0.990):
    IF RotSpeed < 1439 AND AirTemp-ProcessTemp > -8.82 THEN fail (CF 0.95)
    ELSE ok
  LLM's reasons:
    - Low rotational speed combined with a small air-process temperature gap matches the known heat dissipation failure condition.

## ai4i_osf
True rules:
    IF ToolWear * Torque > 11,000 minNm AND Type is L THEN fail
    IF ToolWear * Torque > 12,000 minNm AND Type is M THEN fail
    IF ToolWear * Torque > 13,000 minNm AND Type is H THEN fail
SENSE-F (test balanced accuracy 0.992):
    IF Torque*ToolWear is HIGH THEN fail (CF 0.96)   [Torque*ToolWear HIGH = starts at 8983, fully from 11175]
    ELSE ok
  LLM's reasons:
    - The product of torque and tool wear separates fail points better than either part alone.
SENSE (crisp) (test balanced accuracy 0.994):
    IF Torque*ToolWear > 10617 THEN fail (CF 0.98)
    ELSE ok
  LLM's reasons:
    - Failures cluster where high torque and long tool wear multiply to a large overstrain product.

## ai4i_pwf
True rules:
    IF Torque * RotSpeed * 2*pi/60 < 3500 W (Torque*RotSpeed < 33,423) THEN fail
    IF Torque * RotSpeed * 2*pi/60 > 9000 W (Torque*RotSpeed > 85,944) THEN fail
SENSE-F (test balanced accuracy 0.991):
    IF Torque*RotSpeed is HIGH THEN fail (CF 0.98)   [Torque*RotSpeed HIGH = starts at 81494, fully from 83854]
    IF RotSpeed is HIGH AND Torque is LOW THEN fail (CF 0.91)   [RotSpeed HIGH = starts at 1812, fully from 2386; Torque LOW = fully up to 15.2, gone by 36.9]
    IF Torque is MEDIUM THEN ok (CF 0.88)   [Torque MEDIUM = from 15.2 to 68.1, peak at 36.9]
    ELSE ok
  LLM's reasons:
    - Missed failures with high torque and low speed have high mechanical power, which fits an over-power failure.
    - Correct fail cases include high speed with low torque, a combination that the low-torque-speed product rules do not capture cleanly and that the false alarms rarely show.
    - Most missed ok points sit at medium torque and low rotational speed, a region where true failures are less common. [said about the longer rule it was pruned from: IF Torque is MEDIUM AND RotSpeed is LOW THEN ok]
SENSE (crisp) (test balanced accuracy 0.987):
    IF RotSpeed*Torque > 81838 THEN fail (CF 0.97)
    IF RotSpeed*Torque < 38570 THEN fail (CF 0.92)
    ELSE ok
  LLM's reasons:
    - Very high mechanical power (speed times torque) is a known trigger for power-failure cycles.
    - Very low mechanical power (speed times torque) is the other power-failure regime, and several missed fails sit there.
