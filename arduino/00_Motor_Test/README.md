# Motor Test

Runs the motors forward, backward, left and right in a loop so you can check the wiring. Upload this before any other project.

## Extra parts

Only the common hardware (Arduino, L298N, motors, battery).

## Tuning

- Lift the wheels off the ground before powering on.
- If one side spins backwards, swap that side's two motor wires on the L298N.
- If left and right are swapped, swap the OUT1/OUT2 motor pair with OUT3/OUT4.
- `TEST_SPEED` sets how fast the test runs (0–255).

## Upload

Open `00_Motor_Test.ino` in the Arduino IDE, select **Arduino Uno**, and click **Upload**.
