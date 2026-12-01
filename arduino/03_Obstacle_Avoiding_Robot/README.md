# Obstacle Avoiding Robot

Drives forward until something is closer than 25 cm. Then it backs up, looks left and right with the servo, and turns toward the side with more space. If both sides are blocked, it turns around.

## Extra parts

HC-SR04 ultrasonic sensor on the SG90 servo (same as project 01).

## Extra wiring

Motors and L298N are wired as in the [main pin map](../../README.md#arduino-pin-map-same-for-every-arduino-project).

| Part | Part pin | Arduino pin |
|------|----------|-------------|
| HC-SR04 | VCC / TRIG / ECHO / GND | 5V / D10 / D9 / GND |
| SG90 servo | Signal / + / − | D8 / 5V / GND |

## Tuning

- `OBSTACLE_DISTANCE` sets how close it gets before reacting (cm).
- Tune `TURN_TIME` until one turn is about 90° on your floor.
- If it turns toward obstacles, swap `SERVO_LEFT` and `SERVO_RIGHT`.

## Upload

Open `03_Obstacle_Avoiding_Robot.ino` in the Arduino IDE, select **Arduino Uno**, and click **Upload**.
