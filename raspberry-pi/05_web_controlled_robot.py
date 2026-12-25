#!/usr/bin/env python3
"""
05 - Web Controlled Robot (Raspberry Pi + Flask)
Drive the robot from any phone or laptop browser on the same Wi-Fi.

    python3 05_web_controlled_robot.py
    then open  http://<pi-ip-address>:5000  (find the IP with: hostname -I)
    and type the password that the program prints.

To choose your own password (at least 8 characters):

    ROBOT_PASSWORD='something long' python3 05_web_controlled_robot.py

Hold a button to drive, let go to stop. The robot also stops by itself if the
page stops sending commands (for example the phone loses Wi-Fi).

The page uses plain HTTP, so someone who can already read your Wi-Fi traffic could
see the password. Use a Wi-Fi network with a strong password, never the internet.
"""
import hmac
import os
import secrets
import sys
import threading
import time
from urllib.parse import urlsplit

from flask import Flask, abort, jsonify, redirect, render_template_string, request, session

from robot_hw import make_robot

SPEED = 0.6
SAFETY_TIMEOUT = 0.6   # seconds without a command -> stop
MIN_PASSWORD = 8
MAX_TRIES = 5          # wrong passwords from one address before it has to wait
WAIT_S = 30

LOGIN_PAGE = """<!doctype html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Robot login</title>
<style>
 body{font-family:sans-serif;text-align:center;background:#111;color:#eee;margin:0;padding:40px 20px}
 input,button{font-size:20px;padding:12px;border-radius:10px;border:0;margin:6px}
 button{background:#2d6cdf;color:#fff}
</style></head><body>
<h2>Robot login</h2>
<form method="post" action="/login">
 <label for="password">Password</label><br>
 <input id="password" name="password" type="password" autocomplete="current-password" required autofocus>
 <button>Log in</button>
</form>
<p role="alert">{{ message }}</p>
</body></html>"""

PAGE = """<!doctype html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Robot control</title>
<style>
 body{font-family:sans-serif;text-align:center;background:#111;color:#eee;margin:0;padding:20px;user-select:none}
 .pad{display:grid;grid-template-columns:repeat(3,90px);gap:12px;justify-content:center;margin-top:30px}
 button{height:90px;font-size:32px;border:0;border-radius:16px;background:#2d6cdf;color:#fff;touch-action:none}
 button:active{background:#1b4aa8} .stop{background:#c8102e}
</style></head><body>
<h2>Robot control</h2>
<div class="pad">
 <span></span><button data-cmd="forward">&#9650;</button><span></span>
 <button data-cmd="left">&#9664;</button><button class="stop" data-cmd="stop">&#9632;</button><button data-cmd="right">&#9654;</button>
 <span></span><button data-cmd="backward">&#9660;</button><span></span>
</div>
<p id="status">ready</p>
<script>
let timer=null;
// Not named "status": browsers already have window.status, so the text would never change.
const statusLine=document.getElementById('status');
function send(cmd){fetch('/move/'+cmd,{method:'POST'}).then(r=>{if(r.status===401)location.reload();return r.json();}).then(j=>statusLine.textContent=j.state).catch(()=>statusLine.textContent='no connection');}
document.querySelectorAll('button').forEach(b=>{
  b.addEventListener('pointerdown',e=>{e.preventDefault();const c=b.dataset.cmd;send(c);clearInterval(timer);if(c!=='stop')timer=setInterval(()=>send(c),200);});
  ['pointerup','pointerleave','pointercancel'].forEach(ev=>b.addEventListener(ev,()=>{if(timer){clearInterval(timer);timer=null;send('stop');}}));
});
</script></body></html>"""

app = Flask(__name__)
app.secret_key = secrets.token_bytes(32)        # new on every start, so a restart logs everyone out
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict", MAX_CONTENT_LENGTH=4096)
password = ""                                   # set in main(); an empty password never logs in
wrong_tries = {}                                # address -> (count, time of the last one)
robot = None
last_command = time.monotonic()
MOVES = {
    "forward": lambda: robot.forward(SPEED),
    "backward": lambda: robot.backward(SPEED),
    "left": lambda: robot.left(SPEED),
    "right": lambda: robot.right(SPEED),
    "stop": lambda: robot.stop(),
}


@app.before_request
def same_page_only():
    """Refuse requests that another website makes through your browser."""
    origin = request.headers.get("Origin")
    if origin is not None and urlsplit(origin).netloc != request.host:
        abort(403)


@app.route("/")
def index():
    return render_template_string(PAGE if session.get("ok") else LOGIN_PAGE, message="")


@app.route("/login", methods=["POST"])
def login():
    now, who = time.monotonic(), request.remote_addr
    for address in [a for a, (_, when) in wrong_tries.items() if now - when > WAIT_S]:
        del wrong_tries[address]
    count = wrong_tries.get(who, (0, 0))[0]
    if count >= MAX_TRIES:
        return render_template_string(LOGIN_PAGE, message=f"Too many tries. Wait {WAIT_S} seconds."), 429
    given = request.form.get("password", "")
    if password and hmac.compare_digest(given.encode(), password.encode()):
        wrong_tries.pop(who, None)
        session["ok"] = True
        return redirect("/", code=303)
    wrong_tries[who] = (count + 1, now)
    print(f"wrong password from {who}")
    return render_template_string(LOGIN_PAGE, message="Wrong password."), 401


@app.route("/move/<cmd>", methods=["POST"])
def move(cmd):
    global last_command
    if not session.get("ok"):
        return jsonify(state="log in first"), 401
    if cmd not in MOVES:
        return jsonify(state="unknown command"), 400
    last_command = time.monotonic()     # before moving, so the watchdog does not see the old time
    MOVES[cmd]()
    return jsonify(state=cmd)


def watchdog():
    """Stop the robot if commands stop arriving."""
    while True:
        if time.monotonic() - last_command > SAFETY_TIMEOUT and robot.is_active:
            robot.stop()
        time.sleep(0.1)


def choose_password(from_env):
    """Use ROBOT_PASSWORD if it is long enough, or make a random one."""
    if not from_env:
        return secrets.token_urlsafe(9)
    if len(from_env) < MIN_PASSWORD:
        sys.exit(f"ROBOT_PASSWORD needs at least {MIN_PASSWORD} characters.")
    return from_env


def main():
    global robot, password
    from_env = os.environ.get("ROBOT_PASSWORD", "")
    password = choose_password(from_env)
    print("Password: the one in ROBOT_PASSWORD" if from_env else f"Password for this run: {password}")
    robot = make_robot()
    threading.Thread(target=watchdog, daemon=True).start()
    try:
        app.run(host="0.0.0.0", port=5000)
    finally:
        robot.stop()


if __name__ == "__main__":
    main()
