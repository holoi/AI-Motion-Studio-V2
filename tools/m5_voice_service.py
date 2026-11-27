#!/usr/bin/env python3
"""Internal V2 voice worker lifecycle manager.

The worker is a copied TaoGiongDoc CPU FastAPI app living entirely under
``modules/voice``.  This manager is the only component allowed to start or stop
it.  It binds 127.0.0.1 only, refuses duplicate/foreign processes and verifies
the process command line before termination.
"""

import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE_ROOT = os.path.join(ROOT, "modules", "voice")
BACKEND = os.path.join(VOICE_ROOT, "backend")
PYTHON = os.path.join(VOICE_ROOT, ".venv", "Scripts", "python.exe")
RUN_DIR = os.path.join(ROOT, "run")
STATE = os.path.join(RUN_DIR, "voice-service.json")
LOG = os.path.join(RUN_DIR, "voice.log")
DEFAULT_PORT = 8130
HEALTH = "/tts/health"


def now():
    return __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(timespec="seconds")


def out(payload):
    print(json.dumps(payload, ensure_ascii=False))


def read_state():
    try:
        with open(STATE, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def write_state(payload):
    os.makedirs(RUN_DIR, exist_ok=True)
    temp = STATE + ".tmp"
    with open(temp, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    os.replace(temp, STATE)


def signature(port):
    raw = "|".join([ROOT, PYTHON, BACKEND, str(port), "main:app"]).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def port_open(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.4)
        return sock.connect_ex(("127.0.0.1", int(port))) == 0


def alive(pid):
    if not pid:
        return False
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             f"(Get-Process -Id {int(pid)} -ErrorAction SilentlyContinue | Measure-Object).Count"],
            capture_output=True, text=True, timeout=8,
        )
        return result.returncode == 0 and result.stdout.strip() == "1"
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


def command_line(pid):
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             f'(Get-CimInstance Win32_Process -Filter "ProcessId={int(pid)}").CommandLine'],
            capture_output=True, text=True, timeout=10,
        )
        return result.stdout.strip() if result.returncode == 0 else ""
    except (OSError, ValueError, subprocess.SubprocessError):
        return ""


def owned(state):
    if not state or not alive(state.get("pid")):
        return False
    expected = signature(state.get("port"))
    if state.get("signature") != expected:
        return False
    line = command_line(state.get("pid"))
    return "uvicorn" in line and "main:app" in line and "modules\\voice\\backend" in line.replace("/", "\\")


def health(port, timeout=1.5):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{HEALTH}", timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
            return response.status, payload
    except (urllib.error.URLError, ValueError, OSError) as error:
        return None, {"error": str(error)[:300]}


def preflight(port):
    problems = []
    if not os.path.isfile(PYTHON):
        problems.append("voice .venv missing — run modules/voice/bootstrap.bat")
    for name in ("minhquang", "ngochuyen"):
        if not os.path.isfile(os.path.join(VOICE_ROOT, "models", "piper", name + ".onnx")):
            problems.append(f"missing model: {name}")
        if not os.path.isfile(os.path.join(VOICE_ROOT, "models", "piper", name + ".onnx.json")):
            problems.append(f"missing model config: {name}")
    if not shutil.which("ffmpeg") and not os.environ.get("V2_FFMPEG_DIR"):
        problems.append("ffmpeg not found in PATH or V2_FFMPEG_DIR")
    if port_open(port):
        existing = read_state()
        if not owned(existing) or existing.get("port") != port:
            problems.append(f"internal port {port} is used by a foreign process")
    return problems


def start():
    port = int(os.environ.get("V2_VOICE_PORT", str(DEFAULT_PORT)))
    state = read_state()
    if owned(state):
        status, payload = health(port)
        if status == 200:
            out({"status": "already-running", "pid": state["pid"], "port": port, "health": payload})
            return 0
    problems = preflight(port)
    if problems:
        out({"status": "error", "problems": problems})
        return 2
    os.makedirs(RUN_DIR, exist_ok=True)
    env = os.environ.copy()
    env.update({
        "PYTHONUTF8": "1",
        "PYTHONIOENCODING": "utf-8",
        "V2_ROOT": ROOT,
        "V2_VOICE_PORT": str(port),
        "PYTHONPATH": os.pathsep.join([BACKEND, VOICE_ROOT, env.get("PYTHONPATH", "")]),
    })
    flags = 0
    if os.name == "nt":
        flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | 0x00000008  # DETACHED_PROCESS
    with open(LOG, "ab") as sink:
        process = subprocess.Popen(
            [PYTHON, "-m", "uvicorn", "main:app", "--app-dir", BACKEND,
             "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
            cwd=VOICE_ROOT, env=env, stdout=sink, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL, creationflags=flags,
        )
    record = {"pid": process.pid, "port": port, "signature": signature(port),
              "startedAt": now(), "root": ROOT, "voiceRoot": VOICE_ROOT}
    write_state(record)
    for _ in range(120):
        status, payload = health(port)
        if status == 200:
            out({"status": "started", "pid": process.pid, "port": port, "health": payload})
            return 0
        if not alive(process.pid):
            break
        time.sleep(0.25)
    out({"status": "error", "problems": ["worker did not become healthy", open(LOG, encoding="utf-8", errors="replace").read()[-1200:] if os.path.isfile(LOG) else ""]})
    return 3


def stop():
    state = read_state()
    if not state:
        out({"status": "nothing-to-stop"})
        return 0
    if not owned(state):
        out({"status": "refused", "reason": "state does not match a V2-owned voice worker", "pid": state.get("pid")})
        return 4
    pid = int(state["pid"])
    result = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                            capture_output=True, text=True)
    os.remove(STATE)
    out({"status": "stopped", "pid": pid, "taskkill": result.returncode})
    return 0 if result.returncode == 0 else 5


def status():
    state = read_state()
    port = int((state or {}).get("port") or os.environ.get("V2_VOICE_PORT", str(DEFAULT_PORT)))
    status_code, payload = health(port)
    out({"state": state, "owned": owned(state), "port": port,
         "healthHttp": status_code, "health": payload})
    return 0


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else "status"
    if action == "start":
        return start()
    if action == "stop":
        return stop()
    if action == "status":
        return status()
    if action == "health":
        port = int(os.environ.get("V2_VOICE_PORT", str((read_state() or {}).get("port") or DEFAULT_PORT)))
        code, payload = health(port, timeout=4)
        out({"http": code, "health": payload})
        return 0 if code == 200 else 1
    out({"status": "error", "usage": "start|stop|status|health"})
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
