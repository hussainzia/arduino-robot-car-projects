#!/usr/bin/env python3
"""
05 - Web Controlled Robot (Raspberry Pi + Flask)
Drive the robot from any phone or laptop browser on the same Wi-Fi.

    python3 05_web_controlled_robot.py
    then open  http://<pi-ip-address>:5000  (find the IP with: hostname -I)

Hold a button to drive, let go to stop. The robot also stops by itself if the
page stops sending commands (for example the phone loses Wi-Fi).
"""
import threading
import time

from flask import Flask, jsonify, render_template_string

from robot_hw import make_robot

SPEED = 0.6
SAFETY_TIMEOUT = 0.6   # seconds without a command -> stop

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
function send(cmd){fetch('/move/'+cmd,{method:'POST'}).then(r=>r.json()).then(j=>statusLine.textContent=j.state).catch(()=>statusLine.textContent='no connection');}
document.querySelectorAll('button').forEach(b=>{
  b.addEventListener('pointerdown',e=>{e.preventDefault();const c=b.dataset.cmd;send(c);clearInterval(timer);if(c!=='stop')timer=setInterval(()=>send(c),200);});
  ['pointerup','pointerleave','pointercancel'].forEach(ev=>b.addEventListener(ev,()=>{if(timer){clearInterval(timer);timer=null;send('stop');}}));
});
</script></body></html>"""

app = Flask(__name__)
robot = None
last_command = time.monotonic()
MOVES = {
    "forward": lambda: robot.forward(SPEED),
    "backward": lambda: robot.backward(SPEED),
    "left": lambda: robot.left(SPEED),
    "right": lambda: robot.right(SPEED),
    "stop": lambda: robot.stop(),
}


@app.route("/")
def index():
    return render_template_string(PAGE)


@app.route("/move/<cmd>", methods=["POST"])
def move(cmd):
    global last_command
    if cmd not in MOVES:
        return jsonify(state="unknown command"), 400
    MOVES[cmd]()
    last_command = time.monotonic()
    return jsonify(state=cmd)


def watchdog():
    """Stop the robot if commands stop arriving."""
    while True:
        if time.monotonic() - last_command > SAFETY_TIMEOUT and robot.is_active:
            robot.stop()
        time.sleep(0.1)


def main():
    global robot
    robot = make_robot()
    threading.Thread(target=watchdog, daemon=True).start()
    try:
        app.run(host="0.0.0.0", port=5000)
    finally:
        robot.stop()


if __name__ == "__main__":
    main()
