# Raspberry Pi Robot Car Projects

The same 4-wheel robot car, driven by a Raspberry Pi (3B+, 4 or 5) in Python with [gpiozero](https://gpiozero.readthedocs.io/). All projects share one wiring setup, defined once in [`robot_hw.py`](robot_hw.py).

| # | Script | What it does | Extra parts |
|---|--------|--------------|-------------|
| 01 | [`01_motor_test.py`](01_motor_test.py) | Checks every motor turns the right way | none |
| 02 | [`02_obstacle_avoiding.py`](02_obstacle_avoiding.py) | Drives around and steers away from walls | HC-SR04, SG90 servo |
| 03 | [`03_line_following.py`](03_line_following.py) | Follows a black line on a white floor | 2× IR sensors (facing down) |
| 04 | [`04_human_following.py`](04_human_following.py) | Follows a person; servo scans to find them | HC-SR04, SG90 servo |
| 05 | [`05_web_controlled_robot.py`](05_web_controlled_robot.py) | Drive it from a phone browser over Wi-Fi | none |
| 06 | [`06_camera_color_following.py`](06_camera_color_following.py) | Follows a red ball or shirt with the camera | Pi camera module |
| 07 | [`07_yolo_person_following.py`](07_yolo_person_following.py) | Follows a person using YOLO AI detection, with an ultrasonic safety stop | Pi camera, Pi 5 recommended |

## Wiring (BCM GPIO numbers)

| Part | Part pin | Raspberry Pi |
|------|----------|--------------|
| L298N | IN1 / IN2 / ENA | GPIO17 / GPIO27 / GPIO12 |
| L298N | IN3 / IN4 / ENB | GPIO22 / GPIO23 / GPIO13 |
| L298N | OUT1+OUT2 / OUT3+OUT4 | Left motors / right motors |
| HC-SR04 | TRIG | GPIO24 |
| HC-SR04 | ECHO | GPIO25 **through a 1 kΩ + 2 kΩ divider** |
| HC-SR04 | VCC / GND | 5V / GND |
| SG90 servo | Signal / + / − | GPIO18 / 5V / GND |
| IR sensors | Left OUT / Right OUT | GPIO5 / GPIO6 (power them from 3.3V) |
| Pi camera | Ribbon cable | CSI camera port |

**Important**
- GPIO pins are 3.3 V only. The HC-SR04 ECHO pin outputs 5 V and **must** go through the voltage divider: ECHO → 1 kΩ → GPIO25, and GPIO25 → 2 kΩ → GND.
- Remove the ENA and ENB jumpers on the L298N.
- Power the Pi separately: a USB power bank, or a 5 V buck converter from the 7.4 V battery. Do not use the L298N's 5V pin for the Pi. The battery's − must connect to a Pi GND pin.

## Setup

On Raspberry Pi OS (Bookworm or newer):

```bash
sudo apt update
sudo apt install -y python3-gpiozero python3-flask python3-opencv python3-picamera2
git clone https://github.com/hussainzia/arduino-robot-car-projects.git
cd arduino-robot-car-projects/raspberry-pi
python3 01_motor_test.py
```

Stop any script with **Ctrl+C**. Run **01** first. If a side spins backwards, swap that side's motor wires on the L298N.

## Project notes

- **02 / 04:** if the servo looks the wrong way, swap the `LOOK_LEFT` and `LOOK_RIGHT` values. Tune `TURN_TIME` so one turn is about 90°.
- **03:** adjust each IR module's pot until its LED switches cleanly between line and floor. If the robot never moves on white, set `INVERT = True`.
- **05:** run it, then open `http://<pi-ip>:5000` on a phone on the same Wi-Fi (`hostname -I` shows the IP). Type the password that the program prints. To choose your own, start it with `ROBOT_PASSWORD='something long' python3 05_web_controlled_robot.py`. The page uses plain HTTP, so use it only on Wi-Fi with a strong password and never open it to the internet. Hold a button to drive; the robot stops by itself if the connection drops.
- **07 (YOLO):** see the section below.
- **06:** change `COLOR_RANGES` (HSV) to follow a different color. Add `--show` to see the camera view when a monitor is attached.

## 07 · YOLO person following

![YOLO robot 3D model](../hardware/3d-model/yolo_robot_preview.png)

The camera runs **Ultralytics YOLO11n** and the robot follows the person it locks on to. It steers toward their centre, drives faster when they are far away, stops when they are close, and stops at once if the HC-SR04 sees anything closer than 25 cm. If it loses the person, it turns slowly toward where they were last seen for 4 seconds, then waits.

```bash
python3 -m venv --system-site-packages ~/yolo && source ~/yolo/bin/activate
pip install ultralytics ncnn
yolo export model=yolo11n.pt format=ncnn imgsz=320      # one-time: a faster model for the Pi
python3 07_yolo_person_following.py --show              # --show needs a monitor or VNC
```

- **Test without the robot:** `python3 07_yolo_person_following.py --pc` on a laptop with a webcam (motors off).
- **Tuning:** `TARGET_HEIGHT` sets the follow distance (person height as a fraction of the picture), `K_TURN` sets how hard it steers, and `MAX_SPEED` sets the top speed.
- **Speed:** a Pi 5 with the NCNN model is recommended. A Pi 4 works but reacts more slowly, so lower `MAX_SPEED`.
- **Power:** a Pi 5 needs a solid 5 V supply (5 A buck converter or USB-C PD power bank). Brown-outs cause random reboots.

### License note for YOLO

[Ultralytics YOLO](https://github.com/ultralytics/ultralytics) is licensed under **AGPL-3.0**. This repository only imports it; it does not contain Ultralytics code or model weights (`yolo11n.pt` is downloaded by Ultralytics when you run it). Using it in this open-source student project is fine. A commercial or closed-source product built on it needs an [Ultralytics Enterprise license](https://www.ultralytics.com/license), or must itself be released under AGPL-3.0.

Servo jitter is normal with software PWM. On a Pi 3/4 you can smooth it with `sudo apt install pigpio && sudo pigpiod`, then run scripts with `GPIOZERO_PIN_FACTORY=pigpio python3 …`.

## Tested

The control logic of every script is tested on a PC with gpiozero's simulated pins, Flask's test client and synthetic camera frames: run `python3 tests/test_pi_projects.py`. For the YOLO script, the steering, target choice, lost/search logic and main loop are tested with a stand-in detector; the YOLO model itself was not run here. Speeds, distances and turn times still need tuning on the real robot.
