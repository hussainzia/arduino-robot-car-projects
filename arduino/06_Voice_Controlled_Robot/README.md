# Voice Controlled Robot

Speak commands into an Android voice-control Bluetooth app: "forward", "back", "left", "right", "stop". The app converts speech to text and sends it to the robot. Works with apps that send plain words or wrap them like `*forward#`.

## Extra parts

HC-05 or HC-06 Bluetooth module (same wiring as project 04).

## Extra wiring

Motors and L298N are wired as in the [main pin map](../../README.md#arduino-pin-map-same-for-every-arduino-project).

| Part | Part pin | Arduino pin |
|------|----------|-------------|
| HC-05 / HC-06 | VCC / GND | 5V / GND |
| HC-05 / HC-06 | TX | D11 |
| HC-05 / HC-06 | RX | D12 through a 1 kΩ + 2 kΩ voltage divider |

## Tuning

- "forward" and "back" keep driving until you say "stop".
- Tune `TURN_TIME` so "left" and "right" turn about 90°.
- Open the Serial Monitor at 9600 baud to see the words the robot receives.

## Upload

Open `06_Voice_Controlled_Robot.ino` in the Arduino IDE, select **Arduino Uno**, and click **Upload**.
