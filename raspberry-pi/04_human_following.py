#!/usr/bin/env python3
"""
04 - Human Following Robot (Raspberry Pi, ultrasonic + servo)
    person 10-40 cm straight ahead -> drive forward
    closer than 10 cm              -> stop
    nobody ahead -> the servo looks left and right and the robot turns
                    toward the side where it finds the person
"""
from time import sleep

from robot_hw import cm, make_distance_sensor, make_robot, make_servo

STOP_CM = 10
FOLLOW_CM = 40
SPEED = 0.55
TURN_SPEED = 0.65
TURN_TIME = 0.2
LOOK_LEFT, LOOK_RIGHT = 60, -60


def in_range(d):
    return 0 < d <= FOLLOW_CM


def choose_side(left_cm, right_cm):
    """Return 'left', 'right' or None (nobody found)."""
    left_seen, right_seen = in_range(left_cm), in_range(right_cm)
    if left_seen and (not right_seen or left_cm <= right_cm):
        return "left"
    if right_seen:
        return "right"
    return None


def step(robot, sensor, servo):
    front = cm(sensor)
    if front < STOP_CM:
        robot.stop()
        return "stop"
    if in_range(front):
        robot.forward(SPEED)
        return "forward"

    robot.stop()
    servo.angle = LOOK_LEFT
    sleep(0.35)
    left_cm = cm(sensor)
    servo.angle = LOOK_RIGHT
    sleep(0.35)
    right_cm = cm(sensor)
    servo.angle = 0
    sleep(0.25)

    side = choose_side(left_cm, right_cm)
    if side == "left":
        robot.left(TURN_SPEED)
    elif side == "right":
        robot.right(TURN_SPEED)
    if side:
        sleep(TURN_TIME)
        robot.stop()
    return side or "search"


def main():
    robot, sensor, servo = make_robot(), make_distance_sensor(), make_servo()
    servo.angle = 0
    sleep(1)
    try:
        while True:
            print(step(robot, sensor, servo))
            sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        robot.stop()
        servo.detach()


if __name__ == "__main__":
    main()
