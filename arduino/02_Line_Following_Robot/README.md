# Line Following Robot

Follows a black line (about 2 cm wide electrical tape) on a white floor using two IR sensors that straddle the line. When one sensor sees the line, the robot turns toward it. When both see black, it stops.

## Extra parts

2 × IR sensor modules (TCRT5000 / FC-51 type) mounted under the front, facing down, about 1 cm above the floor.

## Extra wiring

Motors and L298N are wired as in the [main pin map](../../README.md#arduino-pin-map-same-for-every-arduino-project).

| Part | Part pin | Arduino pin |
|------|----------|-------------|
| Left IR sensor | VCC / GND / OUT | 5V / GND / A0 |
| Right IR sensor | VCC / GND / OUT | 5V / GND / A1 |

## Tuning

- Turn each sensor's blue pot until its LED changes cleanly between the black line and the white floor.
- If the robot sits still on a white floor (both sensors read "black"), change `#define BLACK HIGH` to `LOW` in the sketch.
- Sharp curves: raise `TURN_BACK`. Wobbling on straights: lower `BASE_SPEED`.

## Upload

Open `02_Line_Following_Robot.ino` in the Arduino IDE, select **Arduino Uno**, and click **Upload**.
