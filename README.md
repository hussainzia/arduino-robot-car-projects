# Arduino & Raspberry Pi Robot Car Projects

Robot car projects for the same 4-wheel chassis: seven for **Arduino Uno** (C++) and seven for **Raspberry Pi** (Python), including a **YOLO AI person-following robot**. Wire the robot once, then upload or run whichever project you want to try.

![Built robot and its SolidWorks 3D model](images/robot_and_3d_model.jpg)

## Arduino projects

| # | Project | What it does | Extra parts |
|---|---------|--------------|-------------|
| 00 | [Motor Test](arduino/00_Motor_Test) | Checks every motor turns the right way | none |
| 01 | [Human Following Robot](arduino/01_Human_Following_Robot) | Follows a person; servo scans to find them | HC-SR04, SG90 servo |
| 02 | [Line Following Robot](arduino/02_Line_Following_Robot) | Follows a black line on a white floor | 2× IR sensors (facing down) |
| 03 | [Obstacle Avoiding Robot](arduino/03_Obstacle_Avoiding_Robot) | Drives around and steers away from walls | HC-SR04, SG90 servo |
| 04 | [Bluetooth Controlled Robot](arduino/04_Bluetooth_Controlled_Robot) | Drive it from an Android app | HC-05 / HC-06 |
| 05 | [Human Following (IR + Ultrasonic)](arduino/05_Human_Following_IR_Ultrasonic) | Follows your hand using IR side sensors | HC-SR04, 2× IR sensors (facing forward) |
| 06 | [Voice Controlled Robot](arduino/06_Voice_Controlled_Robot) | "Forward", "left", "stop" by voice | HC-05 / HC-06 |

## Raspberry Pi projects

| # | Project | What it does | Extra parts |
|---|---------|--------------|-------------|
| 01 | [Motor Test](raspberry-pi/01_motor_test.py) | Checks every motor turns the right way | none |
| 02 | [Obstacle Avoiding](raspberry-pi/02_obstacle_avoiding.py) | Steers away from walls | HC-SR04, SG90 servo |
| 03 | [Line Following](raspberry-pi/03_line_following.py) | Follows a black line | 2× IR sensors |
| 04 | [Human Following](raspberry-pi/04_human_following.py) | Follows a person with ultrasonic + servo | HC-SR04, SG90 servo |
| 05 | [Web Controlled](raspberry-pi/05_web_controlled_robot.py) | Drive from a phone browser over Wi-Fi | none |
| 06 | [Camera Color Following](raspberry-pi/06_camera_color_following.py) | Follows a red object with OpenCV | Pi camera |
| 07 | [YOLO Person Following](raspberry-pi/07_yolo_person_following.py) | Follows a person with YOLO AI + ultrasonic safety stop | Pi camera, Pi 5 |

Raspberry Pi wiring, setup and notes: [raspberry-pi/README.md](raspberry-pi/README.md).

## Common hardware

- Arduino Uno (or Raspberry Pi for the Python projects)
- L298N motor driver
- 4 × TT gear motors with wheels on a 4WD chassis
- 2 × 18650 Li-ion cells (7.4 V) in a holder, plus an on/off switch
- Jumper wires

## Arduino pin map (same for every Arduino project)

| Part | Part pin | Arduino pin |
|------|----------|-------------|
| L298N | IN1 / ENA / IN2 | D2 / D3 / D4 |
| L298N | ENB / IN3 / IN4 | D5 / D6 / D7 |
| L298N | OUT1 / OUT2 | Left motors (front + rear in parallel) |
| L298N | OUT3 / OUT4 | Right motors (front + rear in parallel) |
| SG90 servo | Signal | D8 |
| HC-SR04 | ECHO / TRIG | D9 / D10 |
| HC-05 / HC-06 | TX / RX | D11 / D12 (RX through a 1 kΩ + 2 kΩ divider) |
| IR sensors | Left OUT / Right OUT | A0 / A1 |
| Battery + (via switch) | | L298N +12V and Arduino VIN |
| Battery − | | GND (all grounds connected) |

Remove the ENA and ENB jumpers on the L298N so the Arduino can control motor speed.

The diagram below shows the wiring for projects 01 and 03. For the other projects, add the IR or Bluetooth modules using the pin map above.

![Circuit diagram](hardware/circuit_diagram.png)

## How to upload (Arduino)

1. Install the [Arduino IDE](https://www.arduino.cc/en/software). No extra libraries are needed: `Servo` and `SoftwareSerial` come with it.
2. Open the `.ino` file inside a project folder.
3. Choose **Tools → Board → Arduino Uno** and the right **Port**.
4. Lift the wheels off the ground or switch off the battery, then click **Upload**.
5. Run **00 Motor Test** first. If a side spins backwards, swap that side's motor wires on the L298N.

## Repository layout

```
arduino/00_Motor_Test/ … 06_Voice_Controlled_Robot/   one Arduino sketch per folder
raspberry-pi/                                          Python scripts + shared robot_hw.py + tests
hardware/circuit_diagram.png                           Arduino wiring diagram
hardware/3d-model/                                     SolidWorks-ready STEP assemblies, previews, CAD source
images/                                                photos of the built robot
```

## 3D models (SolidWorks)

| Model | File |
|-------|------|
| YOLO person-following robot (Raspberry Pi 5, Pi camera on a servo mast, two-layer chassis) | [`YOLO_Person_Following_Robot.step`](hardware/3d-model/YOLO_Person_Following_Robot.step) |
| Arduino human-following robot | [`Human_Following_Robot.step`](hardware/3d-model/Human_Following_Robot.step) |

![YOLO robot 3D model](hardware/3d-model/yolo_robot_preview.png)

STEP files open in SolidWorks, Fusion 360 and FreeCAD as assemblies with named, coloured parts. See [hardware/3d-model/README.md](hardware/3d-model/README.md).

## Team

| Member | Responsibility |
|--------|----------------|
| Hussain Zia | Project lead, design, documentation, technical coordination, soldering |

## Acknowledgements

- The Arduino human-following robot is based on the project idea popularised by DIY Builder. The code, circuit diagram and 3D models here are our own versions (rewritten for an L298N driver) and do not include DIY Builder's code or images.
- The YOLO project uses [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) (AGPL-3.0). This repository only calls it and does not include its code or model weights. See [raspberry-pi/README.md](raspberry-pi/README.md#license-note-for-yolo).
- Code, documentation, diagrams and 3D models were developed with the help of Claude, an AI assistant by Anthropic. Commits are marked as co-authored.

## License

[MIT](LICENSE)
