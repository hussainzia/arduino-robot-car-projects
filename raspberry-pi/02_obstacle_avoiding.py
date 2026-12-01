#!/usr/bin/env python3
"""
02 - Obstacle Avoiding Robot (Raspberry Pi)
Drives forward until something is closer than OBSTACLE_CM. Then it backs up,
looks left and right with the servo, and turns toward the side with more space.
If both sides are blocked, it turns around.
"""
from time import sleep

from robot_hw import cm, make_distance_sensor, make_robot, make_servo

OBSTACLE_CM = 25
BLOCKED_CM = 20
SPEED = 0.6
TURN_SPEED = 0.7
BACKUP_TIME = 0.3
TURN_TIME = 0.4        # seconds for about 90 degrees - tune for your floor
LOOK_LEFT, LOOK_RIGHT = 70, -70


def choose_turn(left_cm, right_cm):
    """Return 'around', 'left' or 'right' from the two side distances."""
    if left_cm < BLOCKED_CM and right_cm < BLOCKED_CM:
        return "around"
    return "left" if left_cm > right_cm else "right"


def look(servo, sensor, angle):
    servo.angle = angle
    sleep(0.4)
    return cm(sensor)


def step(robot, sensor, servo):
    """One pass of the control loop."""
    if cm(sensor) > OBSTACLE_CM:
        robot.forward(SPEED)
        return "forward"

    robot.stop()
    robot.backward(SPEED)
    sleep(BACKUP_TIME)
    robot.stop()

    left_cm = look(servo, sensor, LOOK_LEFT)
    right_cm = look(servo, sensor, LOOK_RIGHT)
    servo.angle = 0
    sleep(0.3)

    turn = choose_turn(left_cm, right_cm)
    print(f"Left {left_cm:.0f} cm, right {right_cm:.0f} cm -> {turn}")
    if turn == "left":
        robot.left(TURN_SPEED)
        sleep(TURN_TIME)
    else:
        robot.right(TURN_SPEED)
        sleep(TURN_TIME * (2 if turn == "around" else 1))
    robot.stop()
    return turn


def main():
    robot, sensor, servo = make_robot(), make_distance_sensor(), make_servo()
    servo.angle = 0
    sleep(1)
    try:
        while True:
            step(robot, sensor, servo)
            sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        robot.stop()
        servo.detach()


if __name__ == "__main__":
    main()
