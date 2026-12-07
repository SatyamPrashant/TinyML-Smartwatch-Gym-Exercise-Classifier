"""
Smartwatch Workout Planner Web App (Flask + BLE + Windows Speech Coach)
Opens at: http://localhost:5000

Run:
  "C:/Users/hp/AppData/Local/Programs/Python/Python314/python.exe" workout_web_app.py
"""

import asyncio
import queue
import subprocess
import threading
import time
from flask import Flask, jsonify, render_template_string, request
from bleak import BleakClient, BleakScanner

DEVICE_NAME = "GymWatch_S3"
CHAR_UUID   = "19B10001-E8F2-537E-4F6C-D104768A1214"

DISPLAY_NAMES = {
    "bicep_curls":    "Bicep Curls",
    "jumping_jacks":  "Jumping Jacks",
    "shoulder_press": "Shoulder Press",
    "squats":         "Squats",
    "rest":           "Rest",
}

app = Flask(__name__)
speech_queue = queue.Queue()
state_lock = threading.Lock()

state = {
    "ble_status": "Scanning...",
    "ble_connected": False,
    "watch_exercise": "rest",
    "watch_rep": 0,
    "phase": "IDLE",          # IDLE | PREPARE | ACTIVE | REST | FINISHED
    "plan": [],               # list of {"exercise": str, "target": int}
    "rest_seconds": 60,
    "plan_idx": 0,
    "current_reps": 0,
    "last_watch_rep": 0,
    "halfway_spoken": False,
    "last2_spoken": False,
    "countdown": 0,
    "phase_end_ts": 0.0,
    "next_up": "",
    "status_text": "Enter your workout plan and press Start Workout.",
}


def speak(phrase: str):
    speech_queue.put(phrase)


def tts_worker():
    while True:
        phrase = speech_queue.get()
        if phrase is None:
            break
        print(f"[COACH] {phrase}")
        ps_cmd = (
            "Add-Type -AssemblyName System.Speech; "
            f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{phrase}')"
        )
        subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def on_ble_notify(_sender, data: bytearray):
    raw = data.decode("utf-8", errors="ignore").strip()
    if ":" in raw:
        ex, rep_str = raw.split(":", 1)
        try:
            w_rep = int(rep_str)
        except ValueError:
            w_rep = 0
    else:
        ex, w_rep = raw, 0

    with state_lock:
        prev_ex = state["watch_exercise"]
        state["watch_exercise"] = ex
        state["watch_rep"] = w_rep

        if state["phase"] == "ACTIVE" and state["plan"]:
            target_item = state["plan"][state["plan_idx"]]
            target_ex = target_item["exercise"]
            target_reps = target_item["target"]

            if ex == target_ex:
                if prev_ex != ex or w_rep < state["last_watch_rep"]:
                    state["last_watch_rep"] = 0
                delta = w_rep - state["last_watch_rep"]
                if delta > 0:
                    state["current_reps"] += delta
                    state["last_watch_rep"] = w_rep

                    # Encouraging non-spammy audio cues
                    if target_reps >= 6 and not state["halfway_spoken"] and state["current_reps"] == target_reps // 2:
                        state["halfway_spoken"] = True
                        speak("Halfway there")
                    elif target_reps >= 4 and not state["last2_spoken"] and state["current_reps"] == target_reps - 2:
                        state["last2_spoken"] = True
                        speak("2 more reps")

                    if state["current_reps"] >= target_reps:
                        complete_current_exercise()


def complete_current_exercise():
    """Called with state_lock held."""
    done_ex = DISPLAY_NAMES.get(state["plan"][state["plan_idx"]]["exercise"], "Exercise")
    if state["plan_idx"] + 1 < len(state["plan"]):
        rest_s = state["rest_seconds"]
        next_ex = DISPLAY_NAMES.get(state["plan"][state["plan_idx"] + 1]["exercise"], "")
        state["phase"] = "REST"
        state["phase_end_ts"] = time.time() + rest_s
        state["countdown"] = rest_s
        state["next_up"] = next_ex
        state["rest_warn_10"] = False
        state["status_text"] = f"{done_ex} complete! Resting before {next_ex}."
        speak(f"Great job! {done_ex} complete. Take a {rest_s} second rest.")
    else:
        state["phase"] = "FINISHED"
        state["status_text"] = "Workout Complete! Awesome effort!"
        speak("Workout complete! Great job today!")


def start_prepare_phase():
    """Called with state_lock held."""
    item = state["plan"][state["plan_idx"]]
    ex_name = DISPLAY_NAMES.get(item["exercise"], item["exercise"])
    state["phase"] = "PREPARE"
    state["phase_end_ts"] = time.time() + 4.0
    state["countdown"] = 4
    state["current_reps"] = 0
    state["last_watch_rep"] = 0
    state["halfway_spoken"] = False
    state["last2_spoken"] = False
    state["status_text"] = f"Get ready for {item['target']} {ex_name}..."
    speak(f"Get ready. Starting {item['target']} {ex_name} in 3, 2, 1.")


def timer_worker():
    while True:
        time.sleep(0.25)
        with state_lock:
            now = time.time()
            if state["phase"] == "PREPARE":
                rem = max(0, int(round(state["phase_end_ts"] - now)))
                state["countdown"] = rem
                if now >= state["phase_end_ts"]:
                    item = state["plan"][state["plan_idx"]]
                    ex_name = DISPLAY_NAMES.get(item["exercise"], item["exercise"])
                    state["phase"] = "ACTIVE"
                    state["status_text"] = f"Perform {item['target']} {ex_name}!"
                    speak(f"Begin {ex_name}")
            elif state["phase"] == "REST":
                rem = max(0, int(round(state["phase_end_ts"] - now)))
                state["countdown"] = rem
                if rem == 10 and not state.get("rest_warn_10"):
                    state["rest_warn_10"] = True
                    speak(f"10 seconds left. Next up, {state['next_up']}")
                if now >= state["phase_end_ts"]:
                    state["plan_idx"] += 1
                    start_prepare_phase()


async def ble_loop():
    while True:
        with state_lock:
            state["ble_status"] = "Scanning for GymWatch_S3..."
            state["ble_connected"] = False
        try:
            device = await BleakScanner.find_device_by_name(DEVICE_NAME, timeout=8.0)
            if not device:
                await asyncio.sleep(2.0)
                continue
            async with BleakClient(device) as client:
                with state_lock:
                    state["ble_status"] = f"Connected ({device.name})"
                    state["ble_connected"] = True
                speak("Smartwatch connected")
                await client.start_notify(CHAR_UUID, on_ble_notify)
                while client.is_connected:
                    await asyncio.sleep(0.5)
        except Exception as e:
            with state_lock:
                state["ble_status"] = f"Reconnecting... ({e})"
                state["ble_connected"] = False
            await asyncio.sleep(2.0)


def start_ble_thread():
    asyncio.run(ble_loop())


HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Smartwatch AI Workout Planner</title>
<style>
  body { font-family: 'Segoe UI', sans-serif; background:#0f172a; color:#f8fafc; margin:0; padding:24px; }
  .wrap { max-width:900px; margin:0 auto; }
  .header { display:flex; justify-content:space-between; align-items:center; margin-bottom:20px; }
  h1 { margin:0; color:#22d3ee; font-size:26px; }
  .badge { padding:8px 14px; border-radius:20px; font-weight:600; font-size:13px; }
  .ok { background:#065f46; color:#4ade80; }
  .wait { background:#7c2d12; color:#fdba74; }
  .grid { display:grid; grid-template-columns:1fr 1.2fr; gap:20px; }
  .card { background:#1e293b; border:1px solid #334155; border-radius:14px; padding:20px; }
  label { display:flex; justify-content:space-between; align-items:center; margin:12px 0; font-size:15px; }
  input[type=number] { width:85px; padding:8px; border-radius:8px; border:1px solid #475569; background:#0f172a; color:#fff; font-size:15px; text-align:center; }
  button { padding:11px 18px; border:none; border-radius:9px; font-weight:600; font-size:14px; cursor:pointer; margin-right:8px; margin-top:10px; }
  .btn-start { background:#10b981; color:#052e16; width:100%; font-size:16px; }
  .btn-skip { background:#0284c7; color:#fff; }
  .btn-stop { background:#ef4444; color:#fff; }
  .phase { font-size:13px; font-weight:700; letter-spacing:1px; color:#facc15; text-transform:uppercase; }
  .big-ex { font-size:34px; font-weight:800; margin:8px 0; color:#22d3ee; }
  .big-num { font-size:48px; font-weight:800; margin:10px 0; color:#4ade80; }
  .bar-bg { background:#0f172a; border-radius:10px; height:18px; overflow:hidden; margin:12px 0; }
  .bar-fill { background:linear-gradient(90deg,#06b6d4,#10b981); height:100%; width:0%; transition:width 0.3s; }
  .watch-pill { margin-top:14px; padding:10px 14px; background:#0f172a; border-radius:10px; font-size:13px; color:#94a3b8; }
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <h1>Smartwatch AI Workout Coach</h1>
    <div id="bleBadge" class="badge wait">Scanning...</div>
  </div>
  <div class="grid">
    <div class="card">
      <h2 style="margin-top:0;color:#facc15;font-size:18px;">1. Build Your Workout Plan</h2>
      <label>Squats (reps) <input id="squats" type="number" min="0" value="8"></label>
      <label>Bicep Curls (reps) <input id="bicep_curls" type="number" min="0" value="8"></label>
      <label>Shoulder Press (reps) <input id="shoulder_press" type="number" min="0" value="8"></label>
      <label>Jumping Jacks (reps) <input id="jumping_jacks" type="number" min="0" value="10"></label>
      <label>Rest Timer (sec) <input id="rest_sec" type="number" min="5" value="60"></label>
      <button class="btn-start" onclick="startWorkout()">Start Workout</button>
      <div style="margin-top:6px;">
        <button class="btn-skip" onclick="postCmd('/skip')">Skip Exercise</button>
        <button class="btn-stop" onclick="postCmd('/stop')">Stop</button>
      </div>
    </div>
    <div class="card">
      <div class="phase" id="phase">IDLE</div>
      <div class="big-ex" id="title">Ready</div>
      <div id="statusText" style="color:#cbd5e1;font-size:15px;">Enter your plan and press Start Workout.</div>
      <div class="big-num" id="counter">0 / 0</div>
      <div class="bar-bg"><div class="bar-fill" id="bar"></div></div>
      <div class="watch-pill">
        Watch AI Live Prediction: <b id="watchEx" style="color:#fff;">rest</b>
        &nbsp;|&nbsp; Watch Rep Counter: <b id="watchRep" style="color:#38bdf8;">0</b>
      </div>
    </div>
  </div>
</div>
<script>
async function startWorkout() {
  const payload = {
    plan: [
      {exercise: "squats", target: +document.getElementById("squats").value},
      {exercise: "bicep_curls", target: +document.getElementById("bicep_curls").value},
      {exercise: "shoulder_press", target: +document.getElementById("shoulder_press").value},
      {exercise: "jumping_jacks", target: +document.getElementById("jumping_jacks").value},
    ].filter(x => x.target > 0),
    rest_seconds: +document.getElementById("rest_sec").value || 60
  };
  await fetch("/start", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(payload)});
}
async function postCmd(url) { await fetch(url, {method:"POST"}); }

async function poll() {
  try {
    const r = await fetch("/status");
    const d = await r.json();
    const b = document.getElementById("bleBadge");
    b.textContent = d.ble_status;
    b.className = "badge " + (d.ble_connected ? "ok" : "wait");
    document.getElementById("phase").textContent = d.phase;
    document.getElementById("statusText").textContent = d.status_text;
    document.getElementById("watchEx").textContent = d.watch_exercise;
    document.getElementById("watchRep").textContent = d.watch_rep;

    const counter = document.getElementById("counter");
    const title = document.getElementById("title");
    const bar = document.getElementById("bar");
    if (d.phase === "ACTIVE" && d.plan.length) {
      const item = d.plan[d.plan_idx];
      title.textContent = item.exercise.replace("_", " ").toUpperCase();
      counter.textContent = `${d.current_reps} / ${item.target} reps`;
      bar.style.width = Math.min(100, (d.current_reps / item.target) * 100) + "%";
    } else if (d.phase === "REST") {
      title.textContent = "REST BREAK";
      counter.textContent = `${d.countdown}s left`;
      bar.style.width = Math.min(100, (d.countdown / d.rest_seconds) * 100) + "%";
    } else if (d.phase === "PREPARE") {
      title.textContent = "GET READY";
      counter.textContent = `${d.countdown}s`;
      bar.style.width = "100%";
    } else if (d.phase === "FINISHED") {
      title.textContent = "DONE!";
      counter.textContent = "100%";
      bar.style.width = "100%";
    } else {
      title.textContent = "Ready";
      counter.textContent = "0 / 0";
      bar.style.width = "0%";
    }
  } catch (e) {}
}
setInterval(poll, 350);
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/status")
def get_status():
    with state_lock:
        return jsonify(state)


@app.route("/start", methods=["POST"])
def start_workout():
    data = request.get_json(force=True)
    plan = [p for p in data.get("plan", []) if p.get("target", 0) > 0]
    rest_s = max(5, int(data.get("rest_seconds", 60)))
    if not plan:
        return jsonify({"ok": False}), 400
    with state_lock:
        state["plan"] = plan
        state["rest_seconds"] = rest_s
        state["plan_idx"] = 0
        start_prepare_phase()
    return jsonify({"ok": True})


@app.route("/skip", methods=["POST"])
def skip_exercise():
    with state_lock:
        if state["phase"] in ("PREPARE", "ACTIVE"):
            complete_current_exercise()
        elif state["phase"] == "REST":
            state["plan_idx"] += 1
            if state["plan_idx"] < len(state["plan"]):
                start_prepare_phase()
            else:
                state["phase"] = "FINISHED"
                state["status_text"] = "Workout Complete!"
    return jsonify({"ok": True})


@app.route("/stop", methods=["POST"])
def stop_workout():
    with state_lock:
        state["phase"] = "IDLE"
        state["status_text"] = "Workout stopped."
    return jsonify({"ok": True})


if __name__ == "__main__":
    threading.Thread(target=tts_worker, daemon=True).start()
    threading.Thread(target=timer_worker, daemon=True).start()
    threading.Thread(target=start_ble_thread, daemon=True).start()
    print("Open Workout Planner in your browser: http://localhost:5000")
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
