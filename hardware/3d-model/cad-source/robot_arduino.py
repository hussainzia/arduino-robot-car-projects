"""Arduino human-following robot - CadQuery model -> STEP for SolidWorks.

Matches the built robot: two-layer wooden 4WD chassis, yellow TT motors and
wheels, Arduino Uno + L298N on the lower deck (wired as in hardware/circuit_diagram.png),
2 x 18650 holder on the upper deck, and the HC-SR04 on an SG90 servo at the front.

    python3 robot_arduino.py ../Human_Following_Robot.step

mm, +X front, +Y left, +Z up, ground z = 0.
"""
import os
import sys

import cadquery as cq
from cadquery import Assembly, Color, Location, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robot_base as base   # noqa: E402  (shared parts: wheels, TT motor, Uno, SG90, HC-SR04)
import robot_yolo as yolo   # noqa: E402  (shared chassis: plates, standoffs, L298N, battery holder)
from robot_base import box  # noqa: E402

TEAL = Color(0.0, 0.45, 0.55)
SERVO_BLUE = Color(0.15, 0.35, 0.85)


def arduino_uno():
    a = Assembly(name="Arduino_Uno")
    a.add(base.uno_pcb(), name="Uno_PCB", color=TEAL)
    a.add(base.uno_parts(), name="USB_B_Jack", color=yolo.SILVER)
    a.add(base.uno_black_parts(), name="Uno_Components", color=yolo.BLACK)
    return a


def sensor_bracket():
    """Small L-bracket on the servo horn that holds the HC-SR04 upright, facing +X."""
    b = box(-6, 8, -12, 12, 0, 3)                       # sits on the horn
    b = b.union(box(0, 3.4, -22.5, 22.5, 0, 26))        # plate behind the sensor board
    return b.cut(box(-1, 4, -6.5, 6.5, 2.5, 7))          # notch for the sensor's header pins / cable


def build():
    a = Assembly(name="Arduino_Human_Following_Robot")
    a.add(yolo.plate(False), name="Lower_Plate", color=yolo.WOOD)
    a.add(yolo.plate(True), name="Upper_Plate", color=yolo.WOOD)
    so = yolo.standoff(yolo.LOW_TOP, yolo.UP_Z0)
    for i, (sx, sy) in enumerate(((100, 52), (100, -52), (-100, 52), (-100, -52), (0, 46), (0, -46))):
        a.add(so, name=f"Standoff_{i + 1}", loc=Location(Vector(sx, sy, 0)), color=yolo.BRASS)

    wheel = Assembly(name="Wheel_65mm_Yellow")
    wheel.add(base.wheel_tire(), name="Tire", color=yolo.BLACK)
    wheel.add(base.wheel_hub(), name="Hub", color=yolo.YELLOW)
    motor = base.tt_motor_assy()
    for tag, (ax, side) in {"FL": (yolo.AXLE_X, 1), "FR": (yolo.AXLE_X, -1),
                            "RL": (-yolo.AXLE_X, 1), "RR": (-yolo.AXLE_X, -1)}.items():
        a.add(wheel, name=f"Wheel_{tag}",
              loc=Location(Vector(ax, side * yolo.WHEEL_Y0, yolo.AXLE_Z), Vector(1, 0, 0), -90 if side > 0 else 90))
        if ax > 0 and side > 0:
            rot = (Vector(0, 0, 1), 0)
        elif ax > 0:
            rot = (Vector(1, 0, 0), 180)
        elif side > 0:
            rot = (Vector(0, 1, 0), 180)
        else:
            rot = (Vector(0, 0, 1), 180)
        a.add(motor, name=f"TT_Motor_{tag}",
              loc=Location(Vector(ax, side * yolo.MOTOR_OUT_Y, yolo.AXLE_Z), rot[0], rot[1]))

    # ---- lower deck: L298N (rear) + Arduino Uno (front, USB toward the rear) ----
    a.add(yolo.l298n(), name="L298N", loc=Location(Vector(-28, 0, yolo.LOW_TOP + 3)))
    a.add(cq.Workplane().add(box(-18, 18, -18, 18, 0, 3)), name="L298N_Spacer",
          loc=Location(Vector(-28, 0, yolo.LOW_TOP)), color=yolo.WHITE)
    ux, uy = 8.0, -base.UNO_W / 2
    for i, (hx, hy) in enumerate(base.UNO_HOLES):
        a.add(cq.Workplane().add(base.cyl_z(5, 0, 5, hx, hy)), name=f"Uno_Standoff_{i + 1}",
              loc=Location(Vector(ux, uy, yolo.LOW_TOP)), color=yolo.BRASS)
    a.add(arduino_uno(), name="Arduino_Uno", loc=Location(Vector(ux, uy, yolo.LOW_TOP + 5)))

    # ---- upper deck: battery holder (rear), servo + ultrasonic (front) ----
    a.add(yolo.battery_holder(), name="Battery_Holder", loc=Location(Vector(-40, 0, yolo.UP_TOP)))
    sx = 95.0
    servo = Assembly(name="SG90_Servo")
    servo.add(base.sg90_body(), name="Servo_Body", color=SERVO_BLUE)
    servo.add(base.sg90_spline(), name="Output_Spline", color=yolo.WHITE)
    servo.add(base.sg90_horn(), name="Servo_Horn", color=yolo.WHITE)
    a.add(servo, name="SG90_Servo", loc=Location(Vector(sx, 0, yolo.UP_TOP)))
    bz = yolo.UP_TOP + 31.2
    a.add(sensor_bracket(), name="Sensor_Bracket", loc=Location(Vector(sx, 0, bz)), color=yolo.WHITE)
    us = Assembly(name="HC-SR04")
    us.add(base.hcsr04_pcb(), name="HC-SR04_PCB", color=Color(0.1, 0.3, 0.7))
    us.add(base.hcsr04_cans(), name="Transducers", color=yolo.SILVER)
    us.add(base.hcsr04_mesh(), name="Transducer_Mesh", color=Color(0.25, 0.25, 0.25))
    us.add(base.hcsr04_pins(), name="Header_Pins", color=yolo.BLACK)
    # base HC-SR04 parts sit at x 3.4..5 (board) in their own frame; the bracket plate ends at x 3.4
    a.add(us, name="HC-SR04", loc=Location(Vector(sx, 0, bz + 3 - (base.HOLD_H / 2 - 10))))
    return a


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "Human_Following_Robot.step"
    build().save(out, exportType="STEP")
    print("saved", out)
