# Human Following Robot (IR + Ultrasonic)

The classic follow-me design: the ultrasonic sensor looks straight ahead and two IR obstacle sensors look front-left and front-right. Hold your hand in front and the robot drives forward; move it to one side and the robot turns to follow. No servo needed.

## Extra parts

HC-SR04 facing forward, plus 2 × IR obstacle sensor modules (FC-51 type) on the front corners, facing forward.

## Extra wiring

Motors and L298N are wired as in the [main pin map](../../README.md#arduino-pin-map-same-for-every-arduino-project).

| Part | Part pin | Arduino pin |
|------|----------|-------------|
| HC-SR04 | VCC / TRIG / ECHO / GND | 5V / D10 / D9 / GND |
| Left IR sensor | VCC / GND / OUT | 5V / GND / A0 |
| Right IR sensor | VCC / GND / OUT | 5V / GND / A1 |

## Tuning

- Set each IR module's pot so it detects a hand at about 15–20 cm.
- `MIN_DISTANCE` and `MAX_DISTANCE` set the forward-follow range (cm).
- If your IR modules output HIGH when they see something, change `DETECTED` to `HIGH`.

## Upload

Open `05_Human_Following_IR_Ultrasonic.ino` in the Arduino IDE, select **Arduino Uno**, and click **Upload**.
