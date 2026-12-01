#!/usr/bin/env python3
"""
07 - YOLO Person Following Robot (Raspberry Pi + Pi camera + Ultralytics YOLO)

The camera finds people with a YOLO neural network and the robot follows the
person it locked on to:

    person left / right of centre  -> steer toward them
    person small (far away)        -> drive forward, faster when further
    person big (close)             -> stop
    obstacle closer than 25 cm     -> stop (HC-SR04 safety check)
    person lost                    -> keep going briefly, then turn slowly toward
                                      the side they were last seen, then stop

Hardware: Raspberry Pi 5 (Pi 4 works, slower), Pi camera, plus the robot in
robot_hw.py. The servo holds the camera straight ahead.

Install (on the Pi):
    sudo apt install -y python3-picamera2 python3-opencv
    python3 -m venv --system-site-packages ~/yolo && source ~/yolo/bin/activate
    pip install ultralytics ncnn
    yolo export model=yolo11n.pt format=ncnn imgsz=320    # fast model for the Pi

License: this file is MIT like the rest of the repo. It imports Ultralytics YOLO,
which is AGPL-3.0; commercial / closed-source use of YOLO needs an Ultralytics
Enterprise license. See README.md "License note for YOLO".

Run:
    python3 07_yolo_person_following.py           # on the robot
    python3 07_yolo_person_following.py --show    # with a preview window
    python3 07_yolo_person_following.py --pc      # test on a laptop webcam, no motors
"""
import argparse
import os
import time

# ---------- Tuning ----------
CONFIDENCE = 0.5        # minimum YOLO confidence for a person
TARGET_HEIGHT = 0.55    # person box height / frame height at the follow distance (about 1.2 m)
STOP_HEIGHT = 0.80      # closer than this -> stop
MAX_SPEED = 0.6         # 0..1
K_FORWARD = 1.5         # forward speed per unit of height error
K_TURN = 0.9            # turn speed per unit of centre error (-1..1)
MAX_TURN = 0.5
TURN_DEADBAND = 0.08    # ignore small centre errors so it drives straight
SAFETY_CM = 25          # ultrasonic emergency stop distance
LOST_GRACE = 0.5        # s to keep the last command after losing the person
SEARCH_TIME = 4.0       # s to turn and look for them before giving up
SEARCH_SPEED = 0.35
IMG_SIZE = 320          # YOLO input size (320 is a good speed / accuracy balance on a Pi)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def choose_target(boxes, prev_cx=None):
    """
    Pick one person to follow from a list of (x1, y1, x2, y2, conf).
    Sticks with the person nearest the previous target so the robot does not
    jump between people; otherwise takes the biggest (closest) person.
    """
    people = [b for b in boxes if b[4] >= CONFIDENCE]
    if not people:
        return None
    if prev_cx is not None:
        return min(people, key=lambda b: abs((b[0] + b[2]) / 2 - prev_cx))
    return max(people, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))


def control(box, frame_w, frame_h):
    """Turn a target box into (left, right) motor speeds from -1 to 1."""
    x1, y1, x2, y2 = box[:4]
    centre_err = ((x1 + x2) / 2 - frame_w / 2) / (frame_w / 2)     # -1 left .. +1 right
    height = (y2 - y1) / frame_h

    forward = 0.0 if height >= STOP_HEIGHT else clamp(K_FORWARD * (TARGET_HEIGHT - height), 0.0, MAX_SPEED)
    turn = 0.0 if abs(centre_err) < TURN_DEADBAND else clamp(K_TURN * centre_err, -MAX_TURN, MAX_TURN)
    return clamp(forward + turn, -1, 1), clamp(forward - turn, -1, 1)


class Follower:
    """Keeps the follow / lost / search state between frames."""

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.prev_cx = None
        self.last_cmd = (0.0, 0.0)
        self.last_seen = None
        self.last_side = 1          # +1 right, -1 left

    def update(self, boxes, frame_w, frame_h, front_cm=None):
        """Return ((left, right), state_text) for one camera frame."""
        now = self.clock()
        if front_cm is not None and 0 < front_cm < SAFETY_CM:
            return (0.0, 0.0), "obstacle"

        target = choose_target(boxes, self.prev_cx)
        if target is not None:
            self.prev_cx = (target[0] + target[2]) / 2
            self.last_side = 1 if self.prev_cx > frame_w / 2 else -1
            self.last_seen = now
            self.last_cmd = control(target, frame_w, frame_h)
            return self.last_cmd, "following"

        if self.last_seen is None:
            return (0.0, 0.0), "waiting"
        lost_for = now - self.last_seen
        if lost_for < LOST_GRACE:
            return self.last_cmd, "lost"
        self.prev_cx = None
        if lost_for < LOST_GRACE + SEARCH_TIME:
            s = SEARCH_SPEED * self.last_side
            return (s, -s), "searching"
        return (0.0, 0.0), "waiting"


class YoloPersonDetector:
    """Ultralytics YOLO, people only. Uses the NCNN export if it exists (much faster on a Pi)."""

    def __init__(self, model_path=None):
        from ultralytics import YOLO
        if model_path is None:
            model_path = "yolo11n_ncnn_model" if os.path.isdir("yolo11n_ncnn_model") else "yolo11n.pt"
        self.model = YOLO(model_path, task="detect")

    def detect(self, frame_bgr):
        result = self.model.predict(frame_bgr, imgsz=IMG_SIZE, conf=CONFIDENCE, classes=[0], verbose=False)[0]
        xyxy = result.boxes.xyxy.cpu().numpy()
        conf = result.boxes.conf.cpu().numpy()
        return [(*map(float, b), float(c)) for b, c in zip(xyxy, conf)]


def run(detector, grab_frame, robot=None, sensor=None, show=False, max_frames=None):
    """Main loop. Separated from main() so it can be tested with fakes."""
    follower = Follower()
    frames = 0
    fps_time, fps = time.monotonic(), 0.0
    try:
        while max_frames is None or frames < max_frames:
            frame = grab_frame()
            if frame is None:
                break
            h, w = frame.shape[:2]
            boxes = detector.detect(frame)
            front = sensor.distance * 100 if sensor is not None else None
            (left, right), state = follower.update(boxes, w, h, front)
            if robot is not None:
                robot.value = (left, right)

            frames += 1
            if frames % 10 == 0:
                now = time.monotonic()
                fps, fps_time = 10 / (now - fps_time), now
                print(f"{state:10s} L={left:+.2f} R={right:+.2f} people={len(boxes)} {fps:.1f} fps")
            if show:
                import cv2
                for x1, y1, x2, y2, c in boxes:
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                cv2.putText(frame, f"{state} {fps:.0f} fps", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                cv2.imshow("YOLO follower", frame)
                if cv2.waitKey(1) == ord("q"):
                    break
    finally:
        if robot is not None:
            robot.stop()
    return frames


def main():
    ap = argparse.ArgumentParser(description="YOLO person-following robot")
    ap.add_argument("--pc", action="store_true", help="laptop webcam, motors off")
    ap.add_argument("--show", action="store_true", help="show the camera view")
    ap.add_argument("--model", help="YOLO model path (default: yolo11n NCNN export or yolo11n.pt)")
    args = ap.parse_args()

    detector = YoloPersonDetector(args.model)

    if args.pc:
        import cv2
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        grab = lambda: cap.read()[1]                     # noqa: E731
        print("PC test mode - motors are off. Press q in the window to quit.")
        run(detector, grab, show=True)
        cap.release()
        return

    from picamera2 import Picamera2
    from robot_hw import make_distance_sensor, make_robot, make_servo

    robot, sensor, servo = make_robot(), make_distance_sensor(), make_servo()
    servo.angle = 0                                      # camera straight ahead
    cam = Picamera2()
    cam.configure(cam.create_preview_configuration(main={"size": (640, 480), "format": "RGB888"}))
    cam.start()
    time.sleep(1)
    print("Following - press Ctrl+C to stop")
    try:
        run(detector, cam.capture_array, robot, sensor, show=args.show)   # RGB888 = BGR order for OpenCV/YOLO
    except KeyboardInterrupt:
        pass
    finally:
        robot.stop()
        cam.stop()
        servo.detach()


if __name__ == "__main__":
    main()
