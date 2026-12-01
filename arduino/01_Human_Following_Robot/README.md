# Human Following Robot (Ultrasonic + Servo)

Drives toward a person 10–40 cm in front of it and stops when they are closer than 10 cm. If it loses the person, the servo turns the ultrasonic sensor left and right and the robot turns toward whichever side it finds them on.

## Extra parts

HC-SR04 ultrasonic sensor on the SG90 servo.

## Extra wiring

Motors and L298N are wired as in the [main pin map](../../README.md#arduino-pin-map-same-for-every-arduino-project).

| Part | Part pin | Arduino pin |
|------|----------|-------------|
| HC-SR04 | VCC / TRIG / ECHO / GND | 5V / D10 / D9 / GND |
| SG90 servo | Signal / + / − | D8 / 5V / GND |

## Tuning

- `FOLLOW_DISTANCE` and `STOP_DISTANCE` set the following range (cm).
- `FORWARD_SPEED`, `TURN_SPEED` and `TURN_TIME` change how fast it moves and turns.
- If the robot turns away from you, swap `SERVO_LEFT` and `SERVO_RIGHT`.

## Upload

Open `01_Human_Following_Robot.ino` in the Arduino IDE, select **Arduino Uno**, and click **Upload**.
