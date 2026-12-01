# Bluetooth Controlled Robot

Drive the robot from an Android phone with any "Arduino Bluetooth RC Car" style app. Commands: F/B/L/R to move, G/I/H/J for diagonals, S to stop, 0–9 for speed. It stops by itself if the phone disconnects.

## Extra parts

HC-05 or HC-06 Bluetooth module.

## Extra wiring

Motors and L298N are wired as in the [main pin map](../../README.md#arduino-pin-map-same-for-every-arduino-project).

| Part | Part pin | Arduino pin |
|------|----------|-------------|
| HC-05 / HC-06 | VCC / GND | 5V / GND |
| HC-05 / HC-06 | TX | D11 |
| HC-05 / HC-06 | RX | D12 through a 1 kΩ + 2 kΩ voltage divider |

## Tuning

- Pair the phone with the module first (PIN 1234 or 0000), then connect from the app.
- Because Bluetooth uses pins 11/12, you can upload without unplugging the module.
- If your app sends a command only once per button press, set `SIGNAL_TIMEOUT` to 0.

## Upload

Open `04_Bluetooth_Controlled_Robot.ino` in the Arduino IDE, select **Arduino Uno**, and click **Upload**.
