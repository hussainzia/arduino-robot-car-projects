"""YOLO person-following robot (Raspberry Pi version) - CadQuery model -> STEP for SolidWorks.
Styled after the real two-layer wooden 4WD chassis.  mm, +X front, +Y left, +Z up, ground z=0.
"""
import sys

import cadquery as cq
from cadquery import Assembly, Color, Location, Vector

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import robot_base as base  # wheels, TT motor, SG90, HC-SR04, helpers
from robot_base import box, cyl_x, cyl_y, cyl_z

WOOD = Color(0.80, 0.46, 0.22)
YELLOW = Color(0.98, 0.80, 0.10)
BLACK = Color(0.08, 0.08, 0.08)
BRASS = Color(0.80, 0.65, 0.30)
PI_GREEN = Color(0.05, 0.45, 0.20)
SILVER = Color(0.78, 0.78, 0.80)
RED_PCB = Color(0.75, 0.08, 0.12)
BLUE_PCB = Color(0.10, 0.30, 0.75)
WHITE = Color(0.95, 0.95, 0.95)

# ---- layout ----
AXLE_X = 65.0
AXLE_Z = base.AXLE_Z                     # 32.5 (65 mm wheels)
GB_H = base.GB_H
LOW_TOP = AXLE_Z - GB_H / 2              # motors sit on the lower plate: 21.3
T = 3.0                                  # plate thickness
LOW_Z0 = LOW_TOP - T                     # 18.3 ground clearance
UP_Z0 = 62.0                             # upper plate bottom
UP_TOP = UP_Z0 + T                       # 65
PL, PW, PR = 250.0, 140.0, 50.0          # plate length, width, corner radius
MOTOR_OUT_Y = 70.0
WHEEL_Y0 = 72.0


def plate(upper):
    p = box(-PL / 2, PL / 2, -PW / 2, PW / 2, 0, T).edges("|Z").fillet(PR)
    wp = cq.Workplane("XY").workplane(offset=-1)
    cut = (wp.pushPoints([(-60, 0), (60, 0)]).slot2D(36, 9).extrude(T + 2)
           .union(wp.pushPoints([(x, y) for x in (-25, 0, 25) for y in (-40, 40)]).slot2D(18, 6).extrude(T + 2))
           .union(wp.pushPoints([(x, y) for x in (-100, -85, 85, 100) for y in (-22, 0, 22)]).circle(2.5).extrude(T + 2))
           .union(wp.pushPoints([(x, y) for x in range(-45, 50, 15) for y in (-58, 58)]).circle(1.6).extrude(T + 2)))
    if upper:
        cut = cut.union(wp.center(108, 0).slot2D(26, 5, angle=90).extrude(T + 2))   # ribbon / wire pass
    else:
        cut = cut.union(wp.pushPoints([(-112, 0), (112, 0)]).slot2D(14, 5, angle=90).extrude(T + 2))
    p = p.cut(cut)
    return p.translate((0, 0, UP_Z0 if upper else LOW_Z0))


def standoff(z0, z1):
    return cq.Workplane("XY").polygon(6, 5.5).extrude(z1 - z0).faces(">Z").workplane().hole(3).translate((0, 0, z0))


# ---- electronics ----
def l298n():
    a = Assembly(name="L298N_Motor_Driver")
    pcb = box(-21.5, 21.5, -21.5, 21.5, 0, 1.6)
    a.add(pcb, name="L298N_PCB", color=RED_PCB)
    sink = box(-10, 10, 0, 15, 1.6, 26.6)
    for i in range(5):
        sink = sink.cut(box(-11, 11, 3 + i * 2.4, 4.2 + i * 2.4, 10, 27))
    a.add(sink, name="Heatsink", color=BLACK)
    term = box(-21, -11, -20, 20, 1.6, 11.6).union(box(11, 21, -20, 20, 1.6, 11.6)).union(box(-8, 8, -21, -13, 1.6, 11.6))
    a.add(term, name="Screw_Terminals", color=Color(0.1, 0.4, 0.8))
    return a


def buck_converter():
    a = Assembly(name="LM2596_Buck_5V")
    a.add(box(-21.5, 21.5, -10.5, 10.5, 0, 1.6), name="Buck_PCB", color=BLUE_PCB)
    a.add(cyl_z(8, 1.6, 12, -12, 0), name="Capacitor", color=BLACK)
    a.add(box(4, 16, -6, 6, 1.6, 9), name="Inductor", color=Color(0.2, 0.2, 0.2))
    a.add(box(-4, 2, -8, -2, 1.6, 10), name="Trimmer", color=Color(0.2, 0.35, 0.8))
    return a


def raspberry_pi5():
    """85 x 56 board; ports on the -X short edge (rear)."""
    a = Assembly(name="Raspberry_Pi_5")
    pcb = box(0, 85, 0, 56, 0, 1.6)
    for hx, hy in ((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)):
        pcb = pcb.cut(cyl_z(2.75, -1, 3, hx, hy))
    a.add(pcb, name="Pi_PCB", color=PI_GREEN)
    ports = box(-2, 15.5, 2, 15, 1.6, 15.2).union(box(-2, 15.5, 20, 33, 1.6, 17.2)).union(box(-2, 19, 38, 54, 1.6, 15.2))
    a.add(ports, name="USB_Ethernet", color=SILVER)
    a.add(box(30, 60, 15, 45, 1.6, 9.6), name="Active_Cooler", color=Color(0.15, 0.15, 0.15))
    a.add(box(22, 74, 50.5, 55.5, 1.6, 10.1), name="GPIO_Header", color=BLACK)
    a.add(box(75, 80, 18, 40, 1.6, 6), name="CSI_Connectors", color=Color(0.9, 0.9, 0.85))
    return a


def battery_holder():
    a = Assembly(name="Battery_Holder_2x18650")
    h = box(-38.5, 38.5, -20.5, 20.5, 0, 21).edges("|Z").fillet(1.5).cut(box(-36.5, 36.5, -19, 19, 2, 22))
    a.add(h, name="Holder", color=BLACK)
    cells = cyl_x(18.4, -32.5, 32.5, -9.6, 11.4).union(cyl_x(18.4, -32.5, 32.5, 9.6, 11.4))
    a.add(cells, name="Cells", color=Color(0.1, 0.35, 0.2))
    return a


def pi_camera():
    """Camera Module 3 (25 x 24 mm) facing +X, board in the YZ plane."""
    a = Assembly(name="Pi_Camera_Module_3")
    pcb = box(0, 1, -12.5, 12.5, 0, 24)
    for hy, hz in ((-10.5, 2), (10.5, 2), (-10.5, 14.5), (10.5, 14.5)):
        pcb = pcb.cut(cyl_x(2.2, -1, 2, hy, hz))
    a.add(pcb, name="Camera_PCB", color=PI_GREEN)
    a.add(box(1, 5, -4.25, 4.25, 9.25, 17.75), name="Lens_Housing", color=BLACK)
    a.add(cyl_x(7, 5, 11.5, 0, 13.5), name="Lens", color=Color(0.2, 0.2, 0.25))
    return a


def camera_mount():
    """White mast on the servo horn with an L-bracket that holds the camera."""
    m = box(-4, 4, -7, 7, 0, 58)                                     # mast
    m = m.union(box(-4, 6, -14, 14, 58, 61))                         # top shelf
    m = m.union(box(6, 9, -14, 14, 58, 88))                          # camera back plate
    for hy, hz in ((-10.5, 2), (10.5, 2), (-10.5, 14.5), (10.5, 14.5)):
        m = m.cut(cyl_x(2.2, 5, 10, hy, 61 + hz))
    return m


def build():
    a = Assembly(name="YOLO_Person_Following_Robot")
    a.add(plate(False), name="Lower_Plate", color=WOOD)
    a.add(plate(True), name="Upper_Plate", color=WOOD)
    so = standoff(LOW_TOP, UP_Z0)
    for i, (sx, sy) in enumerate(((100, 52), (100, -52), (-100, 52), (-100, -52), (0, 46), (0, -46))):
        a.add(so, name=f"Standoff_{i + 1}", loc=Location(Vector(sx, sy, 0)), color=BRASS)

    wheel = Assembly(name="Wheel_65mm_Yellow")
    wheel.add(base.wheel_tire(), name="Tire", color=BLACK)
    wheel.add(base.wheel_hub(), name="Hub", color=YELLOW)
    motor = base.tt_motor_assy()
    for tag, (ax, side) in {"FL": (AXLE_X, 1), "FR": (AXLE_X, -1), "RL": (-AXLE_X, 1), "RR": (-AXLE_X, -1)}.items():
        a.add(wheel, name=f"Wheel_{tag}",
              loc=Location(Vector(ax, side * WHEEL_Y0, AXLE_Z), Vector(1, 0, 0), -90 if side > 0 else 90))
        if ax > 0 and side > 0:
            rot = (Vector(0, 0, 1), 0)
        elif ax > 0:
            rot = (Vector(1, 0, 0), 180)
        elif side > 0:
            rot = (Vector(0, 1, 0), 180)
        else:
            rot = (Vector(0, 0, 1), 180)
        a.add(motor, name=f"TT_Motor_{tag}", loc=Location(Vector(ax, side * MOTOR_OUT_Y, AXLE_Z), rot[0], rot[1]))

    # lower deck
    a.add(l298n(), name="L298N", loc=Location(Vector(-28, 0, LOW_TOP + 3)))
    a.add(cq.Workplane().add(box(-18, 18, -18, 18, 0, 3)), name="L298N_Spacer", loc=Location(Vector(-28, 0, LOW_TOP)), color=WHITE)
    a.add(buck_converter(), name="Buck_Converter", loc=Location(Vector(32, -22, LOW_TOP)))
    us = Assembly(name="HC-SR04")
    us.add(base.hcsr04_pcb(), name="HC-SR04_PCB", color=Color(0.1, 0.3, 0.7))
    us.add(base.hcsr04_cans(), name="Transducers", color=SILVER)
    us.add(base.hcsr04_mesh(), name="Transducer_Mesh", color=Color(0.25, 0.25, 0.25))
    us.add(base.hcsr04_pins(), name="Header_Pins", color=BLACK)
    a.add(us, name="HC-SR04_Safety_Sensor", loc=Location(Vector(103, 0, LOW_TOP + 4 - (base.HOLD_H / 2 - 10))))
    a.add(box(97, 100.6, -18, 18, LOW_TOP, LOW_TOP + 30), name="Sensor_Bracket", color=WHITE)

    # upper deck
    a.add(battery_holder(), name="Battery_Holder", loc=Location(Vector(-75, 0, UP_TOP)))
    for i, (hx, hy) in enumerate(((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5))):
        a.add(cq.Workplane().add(cyl_z(5, 0, 5, hx, hy)), name=f"Pi_Standoff_{i + 1}",
              loc=Location(Vector(-20, -28, UP_TOP)), color=BRASS)
    a.add(raspberry_pi5(), name="Raspberry_Pi_5", loc=Location(Vector(-20, -28, UP_TOP + 5)))

    sx = 95.0
    servo = Assembly(name="SG90_Pan_Servo")
    servo.add(base.sg90_body(), name="Servo_Body", color=Color(0.15, 0.35, 0.85))
    servo.add(base.sg90_spline(), name="Output_Spline", color=WHITE)
    servo.add(base.sg90_horn(), name="Servo_Horn", color=WHITE)
    a.add(servo, name="SG90_Pan_Servo", loc=Location(Vector(sx, 0, UP_TOP)))
    mast_z = UP_TOP + 31.2
    a.add(camera_mount(), name="Camera_Mast", loc=Location(Vector(sx, 0, mast_z)), color=WHITE)
    a.add(pi_camera(), name="Pi_Camera", loc=Location(Vector(sx + 9, 0, mast_z + 61)))
    return a


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "YOLO_Robot.step"
    build().save(out, exportType="STEP")
    print("saved", out)
