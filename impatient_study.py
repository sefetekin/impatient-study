"""
impatient_study.py - Does an impatient robot rush people into mistakes?

The participant answers multiple-choice questions in a browser window. There is
no visible timer and only correct answers score points, but every answer is
timed. While each question is on screen Reachy does one of three things
(chosen per question, see "Counterbalancing" below):

    calm       slow breathing, gentle antenna sway, looking at the participant
    impatient  from 2 s in: antenna taps, side-to-side head tilts and a glance
               toward the door every few seconds, all aimed at the participant
    busy       from 2 s in: the base turns away to the other side and Reachy
               makes the SAME movements as impatient there, so only who the
               movement is aimed at changes

After each answer Reachy goes back to a neutral pose for 1 s before the next
question appears.

Counterbalancing: every question is in every condition for a third of the
participants (lists A/B/C, picked from the participant number). The order is
shuffled per participant with at most 3 questions of the same condition in a
row. Options are shuffled per participant too.

Results: results/P<number>.csv, one row per answer.

Run from this folder (see README.md for the full commands with the venv):
    no robot   python impatient_study.py -p 1 --no-robot
    simulator  start HRI/start_sim.sh in another terminal, then
               python impatient_study.py -p 1
    real robot python impatient_study.py -p 1 --host reachy-mini.local
Then open http://localhost:8080 in a browser (full screen) for the participant.
Every question impatient (for testing): python impatient_study.py -p 99 --only impatient
Check the movements without the quiz: python impatient_study.py --demo
By default impatient and busy play a soft tap sound (from the laptop) with each antenna tap;
add --no-sound for movement only.
Add --no-busy to drop the busy condition (calm/impatient only).
"""
import argparse
import csv
import json
import math
import os
import random
import struct
import subprocess
import threading
import wave
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from questions import PRACTICE, QUESTIONS

CUE_DELAY_S = 2.0        # impatient/busy movements start this long after the question appears
RESET_S = 1.0            # neutral pause between questions
TIMEOUT_S = 60           # hidden cap: the question moves on (logged as a timeout)
DOOR_YAW_DEG = -35       # where the "glance at the door" looks (negative = robot's right)
BUSY_BODY_DEG = 70       # how far the base turns away in the busy condition (other side from the door)
MAX_RUN = 3              # at most this many questions of the same condition in a row
PORT = 8080
TAP_EVERY_S = 1.5        # antenna tap (and tap sound) every this many seconds
TAP_VOLUME = 0.35        # 0-1, loudness of the tap sound


# ---------------------------------------------------------------- question order

def make_trials(participant, conditions):
    """List of (question, condition) for this participant."""
    n = len(conditions)
    shift = (participant - 1) % n                      # list A, B or C
    trials = [(q, conditions[(i + shift) % n]) for i, q in enumerate(QUESTIONS)]
    rng = random.Random(participant)
    while True:                                        # shuffle until no long runs
        rng.shuffle(trials)
        conds = [c for _, c in trials]
        if n == 1 or all(len(set(conds[i:i + MAX_RUN + 1])) > 1 for i in range(len(conds) - MAX_RUN)):
            break
    shuffled = []                                      # shuffle each question's options
    practice_cond = conditions[0] if n == 1 else "calm"
    for q, c in [(q, practice_cond) for q in PRACTICE] + trials:
        order = list(range(4))
        rng.shuffle(order)
        shuffled.append((q, c, order))
    return "ABC"[shift], shuffled


# ---------------------------------------------------------------- robot behaviour

class Behaviour:
    """Runs in its own thread and streams poses to Reachy 50 times a second."""

    def __init__(self, mini, sound=None):
        self.mini = mini
        self.sound = sound            # path of the tap sound, or None for silent
        self.mode = "neutral"
        self.t0 = time.time()
        self.running = True
        self.last_tap = -1

    def set(self, mode):
        self.mode, self.t0, self.last_tap = mode, time.time(), -1

    def target(self, now):
        """Where everything should be right now: head (yaw, pitch, roll) in degrees,
        antennas [right, left] in radians, base yaw in degrees."""
        t = now - self.t0
        breath = 2.0 * math.sin(2 * math.pi * 0.25 * now)             # always: slow breathing
        sway = 0.15 * math.sin(2 * math.pi * 0.2 * now)
        yaw, pitch, roll, body = 0.0, breath, 0.0, 0.0
        antennas = [sway, -sway]

        if self.mode in ("impatient", "busy") and t > CUE_DELAY_S:
            k = t - CUE_DELAY_S
            roll = 8.0 * math.sin(2 * math.pi * 0.4 * k)                 # side-to-side head tilts
            phase = k % TAP_EVERY_S                                      # antenna tap every 1.5 s
            tap = 0.7 * math.sin(math.pi * phase / 0.3) if phase < 0.3 else 0.0
            antennas = [sway + tap, -sway - tap]
            if k % 4.0 > 3.0:                                            # glance away for 1 s every 4 s
                yaw = DOOR_YAW_DEG
            if self.mode == "busy":                                      # same moves, turned away
                body = BUSY_BODY_DEG
                yaw = body + (-DOOR_YAW_DEG if yaw else 0.0)             # glance further to that side
        return yaw, pitch, roll, antennas, body

    def run(self):
        try:
            self._loop()
        except Exception as e:                  # make a crash visible instead of silently stopping
            import traceback
            traceback.print_exc()
            print(f"\n*** ROBOT THREAD STOPPED: {e} ***\n")

    def _loop(self):
        from reachy_mini.utils import create_head_pose
        cur = None
        n = 0
        while self.running:
            now = time.time()
            yaw, pitch, roll, antennas, body = self.target(now)
            goal = [yaw, pitch, roll, antennas[0], antennas[1], body]
            if cur is None:
                cur = goal
            # smooth every value: fast for head/antennas, slower for the base
            rates = [0.25, 0.25, 0.25, 0.6, 0.6, 0.06]
            cur = [c + r * (g - c) for c, g, r in zip(cur, goal, rates)]
            self.mini.set_target(
                head=create_head_pose(yaw=cur[0], pitch=cur[1], roll=cur[2], degrees=True),
                antennas=[cur[3], cur[4]],
                body_yaw=math.radians(cur[5]))
            n += 1
            if n == 1:
                print("  robot: first pose sent OK")
            self.maybe_tap(now)
            time.sleep(0.02)


    def maybe_tap(self, now):
        """Unless --no-sound: play the tap sound at the start of each antenna tap
        (impatient and busy only, so both get exactly the same sound)."""
        k = now - self.t0 - CUE_DELAY_S
        if self.sound and self.mode in ("impatient", "busy") and k >= 0:
            tap = int(k // TAP_EVERY_S)
            if tap != self.last_tap:
                self.last_tap = tap
                play(self.sound)


def make_tap_sound(path):
    """Writes a short, soft knock (a decaying low tone, 80 ms) to a wav file."""
    rate = 44100
    frames = b"".join(
        struct.pack("<h", int(32767 * TAP_VOLUME * math.exp(-i / (rate * 0.012)) *
                              math.sin(2 * math.pi * 180 * i / rate)))
        for i in range(int(rate * 0.08)))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)
    return path


def play(path):
    """Plays a sound on the laptop without waiting (afplay is built into macOS)."""
    try:
        subprocess.Popen(["afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        pass


class NoRobot:
    """Stands in for Reachy with --no-robot: prints the mode changes."""
    def set(self, mode):
        print(f"  robot: {mode}")


# ---------------------------------------------------------------- web page

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Quiz</title>
<style>
 body{font-family:-apple-system,Helvetica,Arial,sans-serif;background:#f4f4f2;color:#222;
      display:flex;justify-content:center;margin:0;padding:6vh 20px}
 #box{max-width:760px;width:100%}
 h1{font-size:28px} p{font-size:22px;line-height:1.45}
 button{display:block;width:100%;margin:12px 0;padding:18px;font-size:21px;text-align:left;
        border:2px solid #bbb;border-radius:10px;background:#fff;cursor:pointer}
 button:hover{border-color:#555}
 #start{text-align:center;background:#333;color:#fff;border-color:#333}
 .small{font-size:16px;color:#777}
</style></head><body><div id="box"></div>
<script>
const box = document.getElementById('box');
let q = null, shownAt = 0, timer = null;

function intro() {
  box.innerHTML = `<h1>Help Reachy learn how people reason</h1>
   <p>Reachy is learning how people reason and collects each of your answers. Each question has
   four options. <b>Take as long as you need: only correct answers count.</b>
   You get one point per correct answer, and the highest score wins a prize.</p>
   <p>The first three questions are practice.</p>
   <button id="start" onclick="next()">Start</button>`;
}

async function next() {
  q = await (await fetch('/next')).json();
  if (q.done) {
    box.innerHTML = `<h1>All done, thank you!</h1><p>Your score: <b>${q.score}</b> out of ${q.total}.</p>
      <p class="small">Please tell the experimenter you have finished.</p>`;
    return;
  }
  box.innerHTML = `<p class="small">${q.practice ? 'Practice' : 'Question ' + q.number + ' of ' + q.total}</p>
    <p>${q.text}</p>` + q.options.map((o, i) => `<button onclick="answer(${i})">${o}</button>`).join('');
  shownAt = performance.now();
  timer = setTimeout(() => answer(-1), q.timeout * 1000);
}

async function answer(i) {
  clearTimeout(timer);
  const rt = (performance.now() - shownAt) / 1000;
  box.innerHTML = '';
  await fetch('/answer', {method: 'POST', body: JSON.stringify({choice: i, rt: rt})});
  setTimeout(next, q.reset * 1000);
}
intro();
</script></body></html>"""


def tap_sound(args):
    """Path of the tap sound, or None with --no-sound."""
    if args.no_sound:
        return None
    return make_tap_sound(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tap.wav"))


def connect(args):
    """Connects, switches the motors on (they may be off after another app or sleep) and
    moves to the neutral pose."""
    from reachy_mini import ReachyMini
    from reachy_mini.utils import create_head_pose
    if args.host == "localhost":
        mini = ReachyMini(media_backend="no_media")
    else:
        mini = ReachyMini(host=args.host, connection_mode="network", media_backend="no_media")
    print(f"connected to Reachy ({args.host}), switching motors on...")
    mini.enable_motors()
    mini.goto_target(head=create_head_pose(), antennas=[0, 0], body_yaw=0.0, duration=1.5)
    print("Reachy is at the neutral pose")
    return mini


def demo(args, conditions):
    """Shows each behaviour for 8 s in a loop, to check and tune the movements."""
    mini = connect(args)
    robot = Behaviour(mini, tap_sound(args))
    threading.Thread(target=robot.run, daemon=True).start()
    try:
        while True:
            for c in conditions:
                print(f"demo: {c} (movements start after {CUE_DELAY_S:g} s)")
                robot.set(c)
                time.sleep(8)
                robot.set("neutral")
                time.sleep(RESET_S)
    except KeyboardInterrupt:
        pass
    finally:
        robot.running = False
        time.sleep(0.1)
        mini.__exit__(None, None, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-p", "--participant", type=int, default=0)
    ap.add_argument("--host", default="localhost", help="localhost = simulator, or e.g. reachy-mini.local")
    ap.add_argument("--no-robot", action="store_true", help="test the quiz without any robot")
    ap.add_argument("--no-busy", action="store_true", help="only calm and impatient")
    ap.add_argument("--only", choices=["calm", "impatient", "busy"],
                    help="testing: every question (and practice) uses this one condition")
    ap.add_argument("--no-sound", action="store_true",
                    help="silent: no tap sound (by default impatient and busy tap with each antenna tap)")
    ap.add_argument("--demo", action="store_true", help="no quiz: cycle calm/impatient/busy for 8 s each")
    args = ap.parse_args()

    conditions = ["calm", "impatient"] if args.no_busy else ["calm", "impatient", "busy"]
    if args.only:
        conditions = [args.only]
    if args.demo:
        return demo(args, conditions)
    if args.participant < 1:
        raise SystemExit("give a participant number, e.g. -p 1")
    lst, trials = make_trials(args.participant, conditions)
    os.makedirs("results", exist_ok=True)
    path = os.path.join("results", f"P{args.participant:02d}.csv")
    if os.path.exists(path):
        raise SystemExit(f"{path} already exists - use another participant number")
    out = open(path, "w", newline="")
    log = csv.writer(out)
    log.writerow(["participant", "list", "trial", "practice", "qid", "qtype", "condition", "prev_condition",
                  "rt_s", "choice", "correct", "lure_chosen", "timeout", "sound", "time"])

    mini = None
    if args.no_robot:
        robot = NoRobot()
    else:
        mini = connect(args)
        robot = Behaviour(mini, tap_sound(args))
        threading.Thread(target=robot.run, daemon=True).start()

    state = {"i": -1, "score": 0, "prev": ""}
    n_main = len(trials) - len(PRACTICE)
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, body, kind="application/json"):
            data = body.encode()
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/":
                return self.send(PAGE, "text/html")
            if self.path != "/next":
                return self.send_error(404)
            with lock:
                state["i"] += 1
                i = state["i"]
                if i >= len(trials):
                    robot.set("neutral")
                    print(f"Finished. Score {state['score']}/{n_main}. Saved {path}")
                    return self.send(json.dumps({"done": True, "score": state["score"], "total": n_main}))
                q, cond, order = trials[i]
                robot.set(cond)
                practice = i < len(PRACTICE)
                print(f"{'practice' if practice else 'Q' + str(i - len(PRACTICE) + 1):>8}  {cond:<9}  {q['id']}")
                self.send(json.dumps({
                    "text": q["text"], "options": [q["options"][k] for k in order],
                    "practice": practice, "number": i - len(PRACTICE) + 1, "total": n_main,
                    "timeout": TIMEOUT_S, "reset": RESET_S}))

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            with lock:
                i = state["i"]
                q, cond, order = trials[i]
                robot.set("neutral")
                practice = i < len(PRACTICE)
                timeout = body["choice"] < 0
                picked = None if timeout else order[body["choice"]]       # index in the original options
                correct = picked == q["answer"]
                if correct and not practice:
                    state["score"] += 1
                log.writerow([args.participant, lst, "" if practice else i - len(PRACTICE) + 1, int(practice), q["id"], q["type"],
                              cond, "" if practice else state["prev"], f"{body['rt']:.3f}",
                              "" if timeout else q["options"][picked], int(correct),
                              int(picked == q["lure"]), int(timeout), int(not args.no_sound), time.strftime("%H:%M:%S")])
                out.flush()
                if not practice:
                    state["prev"] = cond
            self.send("{}")

    print(f"Participant {args.participant}, list {lst}, conditions: {', '.join(conditions)}"
          + (", silent (no tap sound)" if args.no_sound else ", with tap sound"))
    print(f"Open http://localhost:{PORT} in a browser for the participant. Ctrl+C to stop.")
    try:
        ThreadingHTTPServer(("localhost", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        out.close()
        if mini is not None:
            robot.running = False
            time.sleep(0.1)
            from reachy_mini.utils import create_head_pose
            mini.goto_target(head=create_head_pose(), antennas=[0, 0], body_yaw=0.0, duration=1.0)
            mini.__exit__(None, None, None)


if __name__ == "__main__":
    main()
