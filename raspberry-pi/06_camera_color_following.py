#!/usr/bin/env python3
"""
06 - Camera Color Following Robot (Raspberry Pi Camera + OpenCV)
The robot follows a brightly coloured object (default: a red ball or red
T-shirt) using the Pi camera:

    object left of centre  -> turn left
    object right of centre -> turn right
    object centred & small -> drive forward
    object big (close)     -> stop
    object not seen        -> stop

Needs a Raspberry Pi camera module and:  sudo apt install python3-picamera2 python3-opencv
Run with --show to open a preview window when a desktop is attached.
"""
import sys
from time import sleep

import cv2
import numpy as np

from robot_hw import make_robot

WIDTH, HEIGHT = 320, 240
# Red wraps around the HSV hue circle, so it needs two ranges.
COLOR_RANGES = [((0, 120, 70), (10, 255, 255)), ((170, 120, 70), (180, 255, 255))]
MIN_AREA = 300          # pixels - ignore tiny specks
CLOSE_AREA = 15000      # pixels - stop when the object is this big (close)
CENTER_BAND = 0.15      # +/-15 % of the width counts as "centred"
SPEED = 0.45
TURN_SPEED = 0.4


def find_target(frame_bgr):
    """Return (x_center, area) of the biggest matching blob, or None."""
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    mask = np.zeros(hsv.shape[:2], np.uint8)
    for lo, hi in COLOR_RANGES:
        mask |= cv2.inRange(hsv, np.array(lo), np.array(hi))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    biggest = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(biggest)
    if area < MIN_AREA:
        return None
    m = cv2.moments(biggest)
    return m["m10"] / m["m00"], area


def decide(target, width=WIDTH):
    """Map a target to a command: 'left', 'right', 'forward' or 'stop'."""
    if target is None:
        return "stop"
    x, area = target
    offset = (x - width / 2) / width        # -0.5 (far left) .. +0.5 (far right)
    if offset < -CENTER_BAND:
        return "left"
    if offset > CENTER_BAND:
        return "right"
    return "stop" if area > CLOSE_AREA else "forward"


def main():
    from picamera2 import Picamera2        # only available on the Pi

    show = "--show" in sys.argv
    robot = make_robot()
    cam = Picamera2()
    cam.configure(cam.create_preview_configuration(main={"size": (WIDTH, HEIGHT), "format": "RGB888"}))
    cam.start()
    sleep(1)
    actions = {"left": lambda: robot.left(TURN_SPEED), "right": lambda: robot.right(TURN_SPEED),
               "forward": lambda: robot.forward(SPEED), "stop": robot.stop}
    try:
        while True:
            frame = cam.capture_array()        # BGR order with format RGB888
            target = find_target(frame)
            cmd = decide(target)
            actions[cmd]()
            if show:
                if target:
                    cv2.circle(frame, (int(target[0]), HEIGHT // 2), 8, (0, 255, 0), 2)
                cv2.putText(frame, cmd, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.imshow("robot", frame)
                if cv2.waitKey(1) == ord("q"):
                    break
    except KeyboardInterrupt:
        pass
    finally:
        robot.stop()
        cam.stop()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
