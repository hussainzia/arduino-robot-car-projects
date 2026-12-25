"""Tests for the Raspberry Pi projects using gpiozero's simulated pins (no Pi needed).
Run from the raspberry-pi folder:  pip install gpiozero flask opencv-python-headless numpy  &&  python3 tests/test_pi_projects.py
"""
import importlib.util, os, sys, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from gpiozero import Device
from gpiozero.pins.mock import MockFactory, MockPWMPin
Device.pin_factory = MockFactory(pin_class=MockPWMPin)
def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('.py','').replace('0','m0',1), os.path.join(HERE, name))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
import robot_hw
class FakeSensor:
    def __init__(self, seq): self.seq=list(seq)
    @property
    def distance(self): return (self.seq.pop(0) if len(self.seq)>1 else self.seq[0]) / 100
robot = robot_hw.make_robot(); servo = robot_hw.make_servo()

# fast sleeps
import builtins
def nosleep(*a): pass

m1 = load('01_motor_test.py'); print("01 import ok")

m2 = load('02_obstacle_avoiding.py'); m2.sleep = nosleep
assert m2.step(robot, FakeSensor([100]), servo) == "forward" and robot.value == (0.6, 0.6)
assert m2.step(robot, FakeSensor([10, 80, 30]), servo) == "left"
assert m2.step(robot, FakeSensor([10, 30, 80]), servo) == "right"
assert m2.step(robot, FakeSensor([10, 5, 8]), servo) == "around"
assert robot.value == (0, 0) and servo.angle == 0
print("02 obstacle ok")

m3 = load('03_line_following.py')
assert m3.decide(False, False) == (0.45, 0.45)
assert m3.decide(True, False) == (-0.35, 0.55)
assert m3.decide(False, True) == (0.55, -0.35)
assert m3.decide(True, True) == (0, 0)
robot.value = m3.decide(True, False); assert robot.value == (-0.35, 0.55)
l, r = robot_hw.make_line_sensors(); l.pin.drive_high(); time.sleep(0.1); print("03 line ok, left sensor active:", l.is_active)

m4 = load('04_human_following.py'); m4.sleep = nosleep
assert m4.step(robot, FakeSensor([5]), servo) == "stop"
assert m4.step(robot, FakeSensor([25]), servo) == "forward"
assert m4.step(robot, FakeSensor([200, 30, 200]), servo) == "left"
assert m4.step(robot, FakeSensor([200, 200, 30]), servo) == "right"
assert m4.step(robot, FakeSensor([200, 200, 200]), servo) == "search"
print("04 human following ok")

m5 = load('05_web_controlled_robot.py'); m5.robot = robot
c = m5.app.test_client(); robot.stop()
# without the password: login page only, and the motors never move
assert c.get('/').status_code == 200 and b'Robot login' in c.get('/').data
assert c.post('/move/forward').status_code == 401 and robot.value == (0, 0)
assert c.post('/login', data={'password': ''}).status_code == 401     # no password set yet: nobody gets in
m5.password = 'test-password'; m5.wrong_tries.clear()
assert c.post('/login', data={'password': 'wrong \u00e9'}).status_code == 401
assert c.post('/move/forward').status_code == 401 and robot.value == (0, 0)
# too many tries: even the right password has to wait, but only from that address
for _ in range(5): c.post('/login', data={'password': 'wrong'})
assert c.post('/login', data={'password': 'test-password'}).status_code == 429
other = m5.app.test_client()
assert other.post('/login', data={'password': 'test-password'}, environ_base={'REMOTE_ADDR': '10.0.0.9'}).status_code == 303
m5.wrong_tries['127.0.0.1'] = (5, time.monotonic() - m5.WAIT_S - 1)
# the right password opens the control page
r5 = c.post('/login', data={'password': 'test-password'}); assert r5.status_code == 303
assert 'HttpOnly' in r5.headers['Set-Cookie'] and 'SameSite=Strict' in r5.headers['Set-Cookie']
assert b'Robot control' in c.get('/').data
# another website cannot use the login
assert c.post('/move/forward', headers={'Origin': 'https://evil.example'}).status_code == 403 and robot.value == (0, 0)
assert c.post('/move/forward', headers={'Origin': 'http://localhost'}).status_code == 200
assert len(m5.choose_password('')) >= 12 and m5.choose_password('') != m5.choose_password('')
try: m5.choose_password('short'); raise AssertionError('short password accepted')
except SystemExit: pass
import re
script = re.search(r'<script>(.*?)</script>', m5.PAGE, re.S)[1]
assert "getElementById('status')" in script and not re.search(r'(?<![\w.])status\.', script)   # bare "status" is window.status
assert c.post('/move/forward').get_json()['state'] == 'forward' and robot.value == (0.6, 0.6)
assert c.post('/move/left').status_code == 200 and robot.value == (-0.6, 0.6)
assert c.post('/move/fly').status_code == 400
import threading; threading.Thread(target=m5.watchdog, daemon=True).start(); time.sleep(0.9)
assert robot.value == (0, 0), robot.value
print("05 web control ok (watchdog stopped robot)")

m6 = load('06_camera_color_following.py')
import numpy as np, cv2
f = np.zeros((240, 320, 3), np.uint8)
assert m6.decide(m6.find_target(f)) == "stop"
cv2.circle(f, (40, 120), 25, (0, 0, 255), -1);  t = m6.find_target(f); assert m6.decide(t) == "left", t
f[:] = 0; cv2.circle(f, (280, 120), 25, (0, 0, 255), -1); assert m6.decide(m6.find_target(f)) == "right"
f[:] = 0; cv2.circle(f, (160, 120), 25, (0, 0, 255), -1); assert m6.decide(m6.find_target(f)) == "forward"
f[:] = 0; cv2.circle(f, (160, 120), 90, (0, 0, 255), -1); assert m6.decide(m6.find_target(f)) == "stop"
f[:] = 0; cv2.circle(f, (40, 120), 25, (255, 0, 0), -1); assert m6.decide(m6.find_target(f)) == "stop"   # blue ignored
print("06 camera color ok")
print("Projects 01-06: ALL PASSED")

# ---------------- 07 YOLO person following ----------------
import numpy as np
spec = importlib.util.spec_from_file_location("yolo07", os.path.join(HERE, "07_yolo_person_following.py"))
y = importlib.util.module_from_spec(spec); spec.loader.exec_module(y)
W, H = 640, 480
# --- control ---
l, r = y.control((280, 300, 360, 400, .9), W, H); assert l == r and l > 0.4        # centred, far -> straight ahead
l, r = y.control((280, 40, 360, 440, .9), W, H); assert l == r == 0                  # very close -> stop
l, r = y.control((500, 300, 600, 400, .9), W, H); assert l > r                       # on the right -> turn right
l, r = y.control((20, 300, 120, 400, .9), W, H); assert r > l                        # on the left -> turn left
l, r = y.control((20, 40, 120, 440, .9), W, H); assert r > 0 > l                     # close + left -> spin left in place
# --- target choice ---
boxes = [(0, 0, 100, 100, .9), (300, 0, 500, 300, .9), (600, 0, 640, 50, .3)]
assert y.choose_target(boxes)[0] == 300                       # biggest
assert y.choose_target(boxes, prev_cx=40)[0] == 0             # sticks with previous person
assert y.choose_target([(0, 0, 9, 9, .2)]) is None            # low confidence ignored
# --- follower state machine with a fake clock ---
t = [0.0]; f = y.Follower(clock=lambda: t[0])
assert f.update([], W, H)[1] == "waiting"
cmd, s = f.update([(500, 300, 600, 400, .9)], W, H); assert s == "following"
t[0] = 0.3; assert f.update([], W, H) == (cmd, "lost")        # grace: keep last command
t[0] = 1.0; (l, r), s = f.update([], W, H); assert s == "searching" and l > 0 > r   # last seen right -> spin right
t[0] = 6.0; assert f.update([], W, H) == ((0, 0), "waiting")
assert f.update([(280, 300, 360, 400, .9)], W, H, front_cm=15)[1] == "obstacle"
# --- full loop with fake camera + detector + mock robot ---
robot.stop()
class FakeDet:
    seq = [[(280, 300, 360, 400, .9)]] * 3 + [[(500, 300, 600, 400, .9)]] * 2
    def detect(self, frame): return self.seq.pop(0) if self.seq else []
class FakeSensor: distance = 1.0
n = y.run(FakeDet(), lambda: np.zeros((H, W, 3), np.uint8), robot, FakeSensor(), max_frames=5)
assert n == 5 and robot.value == (0, 0)        # stopped cleanly at the end
print("YOLO follower tests: ALL PASSED")
