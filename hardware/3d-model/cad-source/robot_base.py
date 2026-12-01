"""Shared robot parts library (wheels, TT motors, Arduino Uno, SG90, HC-SR04, ...).

Used by robot_arduino.py (Arduino human-following robot) and robot_yolo.py
(Raspberry Pi YOLO robot). Running this file directly builds an older
single-plate concept model with a motor shield; the robot in this repository
is modelled by robot_arduino.py.
Units: mm.  +X = front (sensor direction), +Y = left, +Z = up.  Ground at z = 0.
"""
import cadquery as cq
from cadquery import Assembly, Color, Location, Vector

# ---------------- key dimensions ----------------
WHEEL_D, WHEEL_W = 65.0, 26.0
AXLE_Z = WHEEL_D / 2                 # 32.5
AXLE_X = 70.0                        # front/rear axle position
PLATE_L, PLATE_W, PLATE_T = 170.0, 96.0, 3.0
MOTOR_OUT_Y = 48.0                   # outer face of gearbox
GB_H, GB_T = 22.4, 18.8              # TT gearbox height (Z) and thickness (Y)
PLATE_Z0 = AXLE_Z + GB_H / 2         # plate bottom sits on motor tops (43.7)
PLATE_Z1 = PLATE_Z0 + PLATE_T        # plate top (46.7)
WHEEL_Y0 = 50.0                      # wheel inner face

WHITE = Color(0.95, 0.95, 0.95)
BLACK = Color(0.08, 0.08, 0.08)
BLUE = Color(0.05, 0.30, 0.85)
YELLOW = Color(0.98, 0.80, 0.10)
SILVER = Color(0.75, 0.75, 0.78)
TEAL = Color(0.0, 0.45, 0.55)
GREEN = Color(0.10, 0.55, 0.25)
BRASS = Color(0.80, 0.65, 0.30)
DARK = Color(0.25, 0.25, 0.25)
SERVO_BLUE = Color(0.15, 0.35, 0.85)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_x(d, x0, x1, y, z):
    return cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0).translate((x0, y, z))


def cyl_y(d, y0, y1, x, z):
    return cq.Workplane("XZ").circle(d / 2).extrude(-(y1 - y0)).translate((x, y0, z))


def cyl_z(d, z0, z1, x, y):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


# ---------------- chassis plate ----------------
def chassis_plate():
    p = box(-PLATE_L / 2, PLATE_L / 2, -PLATE_W / 2, PLATE_W / 2, 0, PLATE_T)
    p = p.edges("|Z").fillet(4)
    # slot ladders at front and rear (the black stripes in the photo)
    slots = (cq.Workplane("XY").workplane(offset=-1)
             .pushPoints([(sx, y) for sx in (77.0, -77.0) for y in range(-36, 37, 8)])
             .slot2D(12, 3.2, angle=0).extrude(PLATE_T + 2))
    p = p.cut(slots)
    # general mounting-hole grid
    holes = (cq.Workplane("XY").workplane(offset=-1)
             .pushPoints([(x, y) for x in range(-60, 61, 15) for y in (-36, -12, 12, 36)
                          if not (-52 <= x <= 22 and -30 <= y <= 30)])
             .circle(1.6).extrude(PLATE_T + 2))
    p = p.cut(holes)
    # wire pass-through slot in the middle
    p = p.cut(cq.Workplane("XY").workplane(offset=-1).center(34, 0).slot2D(24, 8).extrude(PLATE_T + 2))
    return p.translate((0, 0, PLATE_Z0))


# ---------------- wheel (axis along local +Z, hub face outward = +Z) ----------------
def wheel_tire():
    t = cq.Workplane("XY").circle(WHEEL_D / 2).circle(21).extrude(WHEEL_W)
    t = t.faces(">Z or <Z").edges().fillet(3)
    # tread grooves
    groove = cq.Workplane("XY").box(3, 8, WHEEL_W + 2).translate((WHEEL_D / 2, 0, WHEEL_W / 2))
    for i in range(24):
        t = t.cut(groove.rotate((0, 0, 0), (0, 0, 1), i * 15))
    return t


def wheel_hub():
    h = cq.Workplane("XY").circle(21).extrude(WHEEL_W - 4).translate((0, 0, 2))
    # dish the outer face and cut 5 spoke windows
    h = h.cut(cq.Workplane("XY").circle(17).extrude(8).translate((0, 0, WHEEL_W - 8)))
    win = cq.Workplane("XY").center(11, 0).circle(4.2).extrude(WHEEL_W)
    for i in range(5):
        h = h.cut(win.rotate((0, 0, 0), (0, 0, 1), i * 72))
    h = h.union(cq.Workplane("XY").circle(5).extrude(WHEEL_W - 5).translate((0, 0, 2)))
    # D-shaft bore
    bore = cq.Workplane("XY").circle(2.75).extrude(WHEEL_W).intersect(
        cq.Workplane("XY").box(5.5, 3.7, 60))
    return h.cut(bore)


# ---------------- TT gear motor (shaft at origin, shaft axis +Y = outward) ----------------
def tt_gearbox():
    g = box(-37, 11, -GB_T, 0, -GB_H / 2, GB_H / 2).edges("|Y").fillet(2)
    for hx in (-20, -28):                                   # through mounting holes
        g = g.cut(cyl_y(3.2, -GB_T - 1, 1, hx, 0))
    g = g.union(cyl_y(9, 0, 1.5, 0, 0))                     # shaft boss
    return g.cut(cyl_y(5.6, -GB_T - 2, 3, 0, 0))            # shaft bore


def tt_shaft():
    s = cyl_y(5.4, -GB_T - 9, 10, 0, 0)
    return s.intersect(box(-2.7, 2.7, -40, 40, -1.85, 1.85))  # double-D flats


def tt_can():
    c = cyl_x(20, -59, -37, -GB_T / 2, 0).intersect(box(-60, -36, -GB_T, 0, -15, 15))
    c = c.union(cyl_x(6, -61, -59, -GB_T / 2, 0))
    return c


def tt_motor_assy():
    a = Assembly(name="TT_Gear_Motor")
    a.add(tt_gearbox(), name="Gearbox", color=YELLOW)
    a.add(tt_shaft(), name="Shaft", color=WHITE)
    a.add(tt_can(), name="Motor_Can", color=SILVER)
    return a


def motor_bracket():
    """White clamp plate on the inner side of the gearbox, hanging from the chassis."""
    b = box(-30, -14, -GB_T - 3, -GB_T, -GB_H / 2, GB_H / 2)
    b = b.cut(cyl_y(3.2, -GB_T - 4, -GB_T + 1, -20, 0)).cut(cyl_y(3.2, -GB_T - 4, -GB_T + 1, -28, 0))
    return b.union(box(-30, -14, -GB_T - 9, -GB_T, GB_H / 2 - 3, GB_H / 2))  # foot screwed to plate


# ---------------- battery holder 2x18650 ----------------
def battery_holder():
    h = box(-38.5, 38.5, -20.5, 20.5, 0, 21).edges("|Z").fillet(1.5)
    h = h.cut(box(-36.5, 36.5, -19, 19, 2, 22))
    return h.translate((0, 0, PLATE_Z0 - 21))


def cells():
    c = cyl_x(18.4, -32.5, 32.5, -9.6, 11.4).union(cyl_x(18.4, -32.5, 32.5, 9.6, 11.4))
    return c.translate((0, 0, PLATE_Z0 - 21))


# ---------------- Arduino Uno + L293D motor shield ----------------
UNO_L, UNO_W, PCB_T = 68.6, 53.3, 1.6
UNO_HOLES = [(14.0, 2.5), (15.3, 50.7), (66.1, 7.6), (66.1, 35.5)]


def uno_pcb():
    p = box(0, UNO_L, 0, UNO_W, 0, PCB_T)
    for hx, hy in UNO_HOLES:
        p = p.cut(cyl_z(3.2, -1, 3, hx, hy))
    return p


def uno_parts():
    usb = box(-6.2, 9.8, 38.0, 50.0, PCB_T, PCB_T + 10.9)
    return usb


def uno_black_parts():
    dc = box(-1.8, 12.4, 3.3, 12.3, PCB_T, PCB_T + 11)
    chip = box(30, 65, 9, 16.5, PCB_T, PCB_T + 4)
    h1 = box(26, 66, 48.5, 51, PCB_T, PCB_T + 8.5)          # digital headers
    h2 = box(27, 63, 2.3, 4.8, PCB_T, PCB_T + 8.5)          # power / analog headers
    return dc.union(chip).union(h1).union(h2)


def shield_pcb():
    return uno_pcb()


def shield_black_parts():
    ics = [box(22, 41.5, 18, 24.4, PCB_T, PCB_T + 3.5), box(22, 41.5, 30, 36.4, PCB_T, PCB_T + 3.5),
           box(46, 56, 22, 28.4, PCB_T, PCB_T + 3.5)]
    out = ics[0]
    for i in ics[1:]:
        out = out.union(i)
    return out.union(box(4, 9, 22, 30, PCB_T, PCB_T + 8.5))  # servo headers


def shield_terminals():
    t = box(14, 36, 0.5, 8.5, PCB_T, PCB_T + 10).union(box(40, 62, 0.5, 8.5, PCB_T, PCB_T + 10))
    t = t.union(box(14, 36, 44.8, 52.8, PCB_T, PCB_T + 10)).union(box(40, 62, 44.8, 52.8, PCB_T, PCB_T + 10))
    return t.union(box(1, 9, 32, 42, PCB_T, PCB_T + 10))   # EXT_PWR


def standoff():
    return cq.Workplane("XY").polygon(6, 5.5).extrude(6).faces(">Z").workplane().hole(2.6)


# ---------------- SG90 micro servo (shaft axis at origin, body bottom z = 0) ----------------
def sg90_body():
    b = box(-6.1, 6.1, -5.9, 16.6, 0, 22.7)
    tabs = box(-6.1, 6.1, -10.75, 21.45, 15.9, 18.4)
    for ty in (-8.35, 19.05):
        tabs = tabs.cut(cyl_z(2.2, 15, 19, 0, ty))
    b = b.union(tabs)
    b = b.union(cyl_z(11.8, 22.7, 26.7, 0, 0)).union(cyl_z(5.5, 22.7, 26.7, 0, 7.5))
    return b


def sg90_spline():
    return cyl_z(4.8, 26.7, 29.7, 0, 0)


def sg90_horn():
    h = cyl_z(7, 27.2, 31.2, 0, 0)
    arm = cq.Workplane("XY").slot2D(22, 5).extrude(1.5).translate((7, 0, 29.7))
    return h.union(arm).cut(cyl_z(4.9, 26, 32, 0, 0))


# ---------------- sensor mast + HC-SR04 holder ----------------
MAST_H = 55.0


def mast():
    return box(-4, 4, -7, 7, 0, MAST_H)


HOLD_X0, HOLD_X1, HOLD_W, HOLD_H = -7.0, 7.0, 52.0, 26.0


def sensor_holder():
    h = box(HOLD_X0, HOLD_X1, -HOLD_W / 2, HOLD_W / 2, 0, HOLD_H).edges("|X").fillet(2)
    h = h.cut(box(HOLD_X0 - 1, HOLD_X1 - 2, -HOLD_W / 2 + 2, HOLD_W / 2 - 2, 2, HOLD_H - 2))
    for ty in (-13, 13):
        h = h.cut(cyl_x(17, HOLD_X1 - 3, HOLD_X1 + 1, ty, HOLD_H / 2))
    return h


def hcsr04_pcb():
    return box(HOLD_X1 - 3.6, HOLD_X1 - 2.0, -22.5, 22.5, HOLD_H / 2 - 10, HOLD_H / 2 + 10)


def hcsr04_cans():
    x0 = HOLD_X1 - 2.0
    c = cyl_x(16, x0, x0 + 12, -13, HOLD_H / 2).union(cyl_x(16, x0, x0 + 12, 13, HOLD_H / 2))
    c = c.cut(cyl_x(13, x0 + 11.4, x0 + 13, -13, HOLD_H / 2)).cut(cyl_x(13, x0 + 11.4, x0 + 13, 13, HOLD_H / 2))
    return c


def hcsr04_mesh():
    x0 = HOLD_X1 - 2.0
    return cyl_x(13, x0 + 11.45, x0 + 11.9, -13, HOLD_H / 2).union(cyl_x(13, x0 + 11.45, x0 + 11.9, 13, HOLD_H / 2))


def hcsr04_pins():
    p = box(HOLD_X1 - 6, HOLD_X1 - 3.6, -5, 5, HOLD_H / 2 - 10, HOLD_H / 2 - 7.5)
    return p


# ---------------- assemble ----------------
def build():
    robot = Assembly(name="Human_Following_Robot")
    robot.add(chassis_plate(), name="Chassis_Plate", color=WHITE)

    # wheels
    wheel = Assembly(name="Wheel_65mm")
    wheel.add(wheel_tire(), name="Tire", color=BLACK)
    wheel.add(wheel_hub(), name="Hub", color=BLUE)
    motor = tt_motor_assy()
    bracket = motor_bracket()

    corners = {"FL": (AXLE_X, 1), "FR": (AXLE_X, -1), "RL": (-AXLE_X, 1), "RR": (-AXLE_X, -1)}
    for tag, (ax, side) in corners.items():
        # wheel: local +Z (hub face) -> outward Y
        wl = Location(Vector(ax, side * WHEEL_Y0, AXLE_Z), Vector(1, 0, 0), -90 if side > 0 else 90)
        robot.add(wheel, name=f"Wheel_{tag}", loc=wl)
        # motor: local body toward -X, shaft outward +Y
        if ax > 0 and side > 0:
            rot = (Vector(0, 0, 1), 0)
        elif ax > 0:
            rot = (Vector(1, 0, 0), 180)
        elif side > 0:
            rot = (Vector(0, 1, 0), 180)
        else:
            rot = (Vector(0, 0, 1), 180)
        ml = Location(Vector(ax, side * MOTOR_OUT_Y, AXLE_Z), rot[0], rot[1])
        robot.add(motor, name=f"TT_Motor_{tag}", loc=ml)
        robot.add(bracket, name=f"Motor_Bracket_{tag}", loc=ml, color=WHITE)

    robot.add(battery_holder(), name="Battery_Holder_2x18650", color=BLACK)
    robot.add(cells(), name="Li-ion_Cells_18650", color=Color(0.1, 0.35, 0.2))

    # Arduino stack (USB to the rear)
    ux, uy = -50.0, -UNO_W / 2
    so = standoff()
    for i, (hx, hy) in enumerate(UNO_HOLES):
        robot.add(so, name=f"Standoff_{i+1}", loc=Location(Vector(ux + hx, uy + hy, PLATE_Z1)), color=BRASS)
    uno = Assembly(name="Arduino_Uno")
    uno.add(uno_pcb(), name="Uno_PCB", color=TEAL)
    uno.add(uno_parts(), name="USB_B_Jack", color=SILVER)
    uno.add(uno_black_parts(), name="Uno_Components", color=BLACK)
    uno_z = PLATE_Z1 + 6
    robot.add(uno, name="Arduino_Uno", loc=Location(Vector(ux, uy, uno_z)))
    shield = Assembly(name="L293D_Motor_Shield")
    shield.add(shield_pcb(), name="Shield_PCB", color=Color(0.1, 0.1, 0.45))
    shield.add(shield_black_parts(), name="Shield_ICs", color=BLACK)
    shield.add(shield_terminals(), name="Screw_Terminals", color=Color(0.1, 0.4, 0.8))
    robot.add(shield, name="L293D_Motor_Shield", loc=Location(Vector(ux, uy, uno_z + PCB_T + 11.5)))

    # servo, mast, sensor
    sx = 62.0
    servo = Assembly(name="SG90_Servo")
    servo.add(sg90_body(), name="Servo_Body", color=SERVO_BLUE)
    servo.add(sg90_spline(), name="Output_Spline", color=WHITE)
    servo.add(sg90_horn(), name="Servo_Horn", color=WHITE)
    robot.add(servo, name="SG90_Servo", loc=Location(Vector(sx, 0, PLATE_Z1)))
    mast_z = PLATE_Z1 + 31.2
    robot.add(mast(), name="Sensor_Mast", loc=Location(Vector(sx, 0, mast_z)), color=WHITE)
    sens_z = mast_z + MAST_H
    robot.add(sensor_holder(), name="Sensor_Holder", loc=Location(Vector(sx, 0, sens_z)), color=WHITE)
    us = Assembly(name="HC-SR04")
    us.add(hcsr04_pcb(), name="HC-SR04_PCB", color=Color(0.1, 0.3, 0.7))
    us.add(hcsr04_cans(), name="Transducers", color=SILVER)
    us.add(hcsr04_mesh(), name="Transducer_Mesh", color=DARK)
    us.add(hcsr04_pins(), name="Header_Pins", color=BLACK)
    robot.add(us, name="HC-SR04", loc=Location(Vector(sx, 0, sens_z)))
    return robot


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "Human_Following_Robot.step"
    r = build()
    r.save(out, exportType="STEP")
    print("saved", out)
