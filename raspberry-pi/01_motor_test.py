#!/usr/bin/env python3
"""
01 - Motor Test (Raspberry Pi)
Runs forward, backward, left, right so you can check every motor turns the
right way. Lift the wheels off the ground first!

If a side spins backwards, swap that side's motor wires on the L298N.
"""
from time import sleep

from robot_hw import make_robot

SPEED = 0.6       # 0.0 - 1.0
STEP_TIME = 1.5   # seconds per movement


def main():
    robot = make_robot()
    steps = [("Forward", robot.forward), ("Backward", robot.backward),
             ("Left", robot.left), ("Right", robot.right)]
    print("Motor test starts in 3 seconds - press Ctrl+C to stop")
    sleep(3)
    try:
        while True:
            for name, move in steps:
                print(name)
                move(SPEED)
                sleep(STEP_TIME)
                robot.stop()
                sleep(0.7)
    except KeyboardInterrupt:
        pass
    finally:
        robot.stop()


if __name__ == "__main__":
    main()
