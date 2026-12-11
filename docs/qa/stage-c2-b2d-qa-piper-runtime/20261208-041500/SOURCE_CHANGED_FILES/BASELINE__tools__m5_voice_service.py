#!/usr/bin/env python3
"""Internal V2 voice worker lifecycle manager.

The worker is a copied TaoGiongDoc CPU FastAPI app living entirely under
``modules/voice``.  This manager is the only component allowed to start or stop
it.  It binds 127.0.0.1 only, refuses duplicate/foreign processes and verifies
the process command line before termination.

C2-A path integration: manages only run_root / voice_worker_state_file /
voice_worker_log_file via PathManager. Development default behavior is
preserved. QA mode is opt-in and fail-closed; QA mode does NOT start/stop a
real worker and does NOT touch production run/ paths.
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
DEFAULT_PORT = 8130
HEALTH = "/tts/health"
QA_WORKER_START_BLOCKED = "QA_WORKER_START_BLOCKED_UNTIL_BACKEND_ISOLATION"
QA_WORKER_STOP_BLOCKED = "QA_WORKER_STOP_BLOCKED_UNTIL_BACKEND_ISOLATION"


class VoiceServicePathError(ValueError):
    """Invalid/unsafe path mode configuration. Fail closed before side effects."""


def _import_path_manager():
    try:
        from path_manager import PathManager  # type: ignore
        return PathManager
    except Exception:
        tools_dir = os.path.join(ROOT, "tools")
        if tools_dir not in sys.path:
            sys.path.insert(0, tools_dir)
        from path_manager import PathManager  # type: ignore
        return PathManager


def resolve_service_paths(env=None, project_root=None):
    """Resolve state/log paths. No filesystem mutation, no process launch."""
    env = os.environ if env is None else env
    project_root = ROOT if project_root is None else os.path.abspath(project_root)
    mode_raw = (env.get("AMS_PATH_MODE") or "").strip()
    qa_root = (env.get("AMS_QA_ROOT") or "").strip()
    run_id = (env.get("AMS_QA_RUN_ID") or "").strip()
    has_qa = bool(qa_root or run_id)
    if not mode_raw:
        if has_qa:
            raise VoiceServicePathError("partial QA path config without AMS_PATH_MODE=qa")
        run_dir = os.path.join(project_root, "run")
        return {"mode": "development", "project_root": project_root, "qa_root": None, "run_id": None,
                "run_dir": run_dir, "state_file": os.path.join(run_dir, "voice-service.json"),
                "log_file": os.path.join(run_dir, "voice.log"), "source": "default"}
    mode = mode_raw.lower()
    if mode in ("development", "dev"):
        if has_qa:
            raise VoiceServicePathError("QA path config is not allowed when AMS_PATH_MODE=development")
        run_dir = os.path.join(project_root, "run")
        return {"mode": "development", "project_root": project_root, "qa_root": None, "run_id": None,
                "run_dir": run_dir, "state_file": os.path.join(run_dir, "voice-service.json"),
                "log_file": os.path.join(run_dir, "voice.log"), "source": "explicit-development"}
    if mode != "qa":
        raise VoiceServicePathError(f"invalid AMS_PATH_MODE: {mode_raw!r}")
    if not qa_root or not run_id:
        raise VoiceServicePathError("AMS_PATH_MODE=qa requires AMS_QA_ROOT and AMS_QA_RUN_ID")
    if not os.path.isabs(qa_root):
        raise VoiceServicePathError("AMS_QA_ROOT must be an absolute path")
    if not os.path.isdir(qa_root):
        raise VoiceServicePathError("AMS_QA_ROOT must exist and be a directory")
    PathManager = _import_path_manager()
    try:
        pm = PathManager.for_qa(project_root, qa_root, run_id)
    except Exception as e:
        raise VoiceServicePathError(f"invalid QA path config: {e}") from e
    return {"mode": "qa", "project_root": pm.get("source_project_root"), "qa_root": str(pm.roots.qa_root),
            "run_id": pm.roots.run_id, "run_dir": pm.get("run_root"),
            "state_file": pm.get("voice_worker_state_file"), "log_file": pm.get("voice_worker_log_file"), "source": "qa"}


def _paths_or_raise(env=None):
    try:
        return resolve_service_paths(env=env)
    except VoiceServicePathError:
        raise
    except Exception as e:
        raise VoiceServicePathError(f"invalid path config: {e}") from e


_DEFAULT_PATHS = resolve_service_paths(env={})
RUN_DIR = _DEFAULT_PATHS["run_dir"]
STATE = _DEFAULT_PATHS["state_file"]
LOG = _DEFAULT_PATHS["log_file"]


def now():
    return __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(timespec="seconds")


def out(payload):
    print(json.dumps(payload, ensure_ascii=False))


def read_state(state_file=None, env=None):
    paths = _paths_or_raise(env) if state_file is None else None
    target = state_file if state_file is not None else paths["state_file"]
    try:
        with open(target, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def _ensure_run_dir(paths):
    if paths["mode"] == "qa":
        qa_root = paths["qa_root"]
        if not qa_root or not os.path.isdir(qa_root):
            raise VoiceServicePathError("AMS_QA_ROOT must exist and be a directory")
    os.makedirs(paths["run_dir"], exist_ok=True)


def write_state(payload, state_file=None, env=None):
    paths = _paths_or_raise(env) if state_file is None else None
    target = state_file if state_file is not None else paths["state_file"]
    run_dir = os.path.dirname(target)
    if paths is not None:
        _ensure_run_dir(paths)
    else:
        os.makedirs(run_dir, exist_ok=True)
    temp = target + ".tmp"
    with open(temp, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    os.replace(temp, target)


def append_log(message, log_file=None, env=None):
    paths = _paths_or_raise(env) if log_file is None else None
    target = log_file if log_file is not None else paths["log_file"]
    if paths is not None:
        _ensure_run_dir(paths)
    else:
        os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "a", encoding="utf-8", errors="replace") as handle:
        handle.write(str(message) + "\n")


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


def preflight(port, paths):
    problems = []
    if not os.path.isfile(PYTHON):
        problems.append("voice .venv missing - run modules/voice/bootstrap.bat")
    for name in ("minhquang", "ngochuyen"):
        if not os.path.isfile(os.path.join(VOICE_ROOT, "models", "piper", name + ".onnx")):
            problems.append(f"missing model: {name}")
        if not os.path.isfile(os.path.join(VOICE_ROOT, "models", "piper", name + ".onnx.json")):
            problems.append(f"missing model config: {name}")
    if not shutil.which("ffmpeg") and not os.environ.get("V2_FFMPEG_DIR"):
        problems.append("ffmpeg not found in PATH or V2_FFMPEG_DIR")
    if port_open(port):
        existing = read_state(paths["state_file"])
        if not owned(existing) or existing.get("port") != port:
            problems.append(f"internal port {port} is used by a foreign process")
    return problems


def start():
    try:
        paths = _paths_or_raise()
    except VoiceServicePathError as e:
        out({"status": "error", "error": str(e), "code": "INVALID_PATH_CONFIG"})
        return 2
    if paths["mode"] == "qa":
        out({"status": "blocked", "code": QA_WORKER_START_BLOCKED, "mode": "qa",
             "reason": "QA mode does not start the voice worker until backend data isolation is implemented",
             "runRoot": paths["run_dir"], "stateFile": paths["state_file"], "logFile": paths["log_file"]})
        return 0
    port = int(os.environ.get("V2_VOICE_PORT", str(DEFAULT_PORT)))
    state = read_state(paths["state_file"])
    if owned(state):
        status_code, payload = health(port)
        if status_code == 200:
            out({"status": "already-running", "pid": state["pid"], "port": port, "health": payload})
            return 0
    problems = preflight(port, paths)
    if problems:
        out({"status": "error", "problems": problems})
        return 2
    _ensure_run_dir(paths)
    env = os.environ.copy()
    env.update({"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "V2_ROOT": ROOT, "V2_VOICE_PORT": str(port),
                "PYTHONPATH": os.pathsep.join([BACKEND, VOICE_ROOT, env.get("PYTHONPATH", "")])})
    flags = 0
    if os.name == "nt":
        flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | 0x00000008
    with open(paths["log_file"], "ab") as sink:
        process = subprocess.Popen(
            [PYTHON, "-m", "uvicorn", "main:app", "--app-dir", BACKEND,
             "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
            cwd=VOICE_ROOT, env=env, stdout=sink, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL, creationflags=flags)
    record = {"pid": process.pid, "port": port, "signature": signature(port),
              "startedAt": now(), "root": ROOT, "voiceRoot": VOICE_ROOT}
    write_state(record, state_file=paths["state_file"], env=os.environ)
    for _ in range(120):
        status_code, payload = health(port)
        if status_code == 200:
            out({"status": "started", "pid": process.pid, "port": port, "health": payload})
            return 0
        if not alive(process.pid):
            break
        time.sleep(0.25)
    tail = ""
    if os.path.isfile(paths["log_file"]):
        with open(paths["log_file"], encoding="utf-8", errors="replace") as handle:
            tail = handle.read()[-1200:]
    out({"status": "error", "problems": ["worker did not become healthy", tail]})
    return 3


def stop():
    try:
        paths = _paths_or_raise()
    except VoiceServicePathError as e:
        out({"status": "error", "error": str(e), "code": "INVALID_PATH_CONFIG"})
        return 2
    if paths["mode"] == "qa":
        out({"status": "blocked", "code": QA_WORKER_STOP_BLOCKED, "mode": "qa",
             "reason": "QA mode does not stop or signal production/real voice workers",
             "stateFile": paths["state_file"]})
        return 0
    state = read_state(paths["state_file"])
    if not state:
        out({"status": "nothing-to-stop"})
        return 0
    if not owned(state):
        out({"status": "refused", "reason": "state does not match a V2-owned voice worker", "pid": state.get("pid")})
        return 4
    pid = int(state["pid"])
    result = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, text=True)
    try:
        os.remove(paths["state_file"])
    except FileNotFoundError:
        pass
    out({"status": "stopped", "pid": pid, "taskkill": result.returncode})
    return 0 if result.returncode == 0 else 5


def status():
    try:
        paths = _paths_or_raise()
    except VoiceServicePathError as e:
        out({"status": "error", "error": str(e), "code": "INVALID_PATH_CONFIG"})
        return 2
    if paths["mode"] == "qa":
        state = read_state(paths["state_file"])
        out({"mode": "qa", "state": state, "owned": False, "port": None, "healthHttp": None, "health": None,
             "blocked": True, "code": QA_WORKER_START_BLOCKED, "stateFile": paths["state_file"],
             "logFile": paths["log_file"], "runRoot": paths["run_dir"]})
        return 0
    state = read_state(paths["state_file"])
    port = int((state or {}).get("port") or os.environ.get("V2_VOICE_PORT", str(DEFAULT_PORT)))
    status_code, payload = health(port)
    out({"state": state, "owned": owned(state), "port": port, "healthHttp": status_code, "health": payload,
         "mode": "development", "stateFile": paths["state_file"], "logFile": paths["log_file"]})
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
        try:
            paths = _paths_or_raise()
        except VoiceServicePathError as e:
            out({"status": "error", "error": str(e), "code": "INVALID_PATH_CONFIG"})
            return 2
        if paths["mode"] == "qa":
            out({"mode": "qa", "http": None, "health": None, "blocked": True, "code": QA_WORKER_START_BLOCKED})
            return 0
        port = int(os.environ.get("V2_VOICE_PORT", str((read_state(paths["state_file"]) or {}).get("port") or DEFAULT_PORT)))
        code, payload = health(port, timeout=4)
        out({"http": code, "health": payload, "mode": "development"})
        return 0 if code == 200 else 1
    out({"status": "error", "usage": "start|stop|status|health"})
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
