#!/usr/bin/env python3
"""
03 - Line Following Robot (Raspberry Pi)
Two IR sensors face down, one each side of a black line on a white floor.

    both on white  -> forward
    left on black  -> turn left
    right on black -> turn right
    both on black  -> stop

If your modules read the opposite way (robot never moves on white), set
INVERT = True.
"""
from time import sleep

from robot_hw import make_line_sensors, make_robot

BASE_SPEED = 0.45
TURN_FORWARD = 0.55   # outer wheels while turning
TURN_BACK = 0.35      # inner wheels go backward for sharper turns
INVERT = False


def decide(left_black, right_black):
    """Return (left_motor, right_motor) speeds from -1.0 to 1.0."""
    if left_black and right_black:
        return (0.0, 0.0)
    if left_black:
        return (-TURN_BACK, TURN_FORWARD)
    if right_black:
        return (TURN_FORWARD, -TURN_BACK)
    return (BASE_SPEED, BASE_SPEED)


def main():
    robot = make_robot()
    left_ir, right_ir = make_line_sensors()
    try:
        while True:
            left_black = left_ir.is_active != INVERT
            right_black = right_ir.is_active != INVERT
            robot.value = decide(left_black, right_black)
            sleep(0.01)
    except KeyboardInterrupt:
        pass
    finally:
        robot.stop()


if __name__ == "__main__":
    main()
