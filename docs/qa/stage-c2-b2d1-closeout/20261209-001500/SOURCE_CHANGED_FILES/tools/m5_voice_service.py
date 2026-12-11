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


def _is_contained(child: str, parent: str) -> bool:
    try:
        child_r = os.path.realpath(str(child))
        parent_r = os.path.realpath(str(parent))
        return os.path.commonpath([child_r, parent_r]) == parent_r
    except Exception:
        return False


def _qa_start_allowed(paths, port):
    # Narrow QA-only startup path. Guard remains active by default.
    if paths["mode"] != "qa":
        return False, "not_qa"
    if (os.environ.get("AMS_QA_ALLOW_WORKER_START") or "").strip() != "1":
        return False, QA_WORKER_START_BLOCKED
    if port == DEFAULT_PORT:
        return False, "QA_PORT_MUST_NOT_USE_DEFAULT_8130"
    # ensure backend config resolves under same QA env (fail-closed)
    try:
        code = r"""
import json, sys
from pathlib import Path
root=Path(sys.argv[1])
sys.path.insert(0, str(root/'modules'/'voice'/'backend'))
sys.path.insert(0, str(root/'tools'))
import config
p=config._VOICE_PATHS
keys=['custom_dict_dir','output_dir','cache_dir','hf_cache_dir','logs_dir','trash_dir','settings_file']
print(json.dumps({'mode':p.get('mode'),'paths':{k:p.get(k) for k in keys}}))
"""
        r = subprocess.run([PYTHON, '-c', code, ROOT], capture_output=True, text=True, env=os.environ.copy(), timeout=30)
        if r.returncode != 0:
            return False, f"QA_BACKEND_CONFIG_CHECK_FAILED:{(r.stderr or r.stdout)[-300:]}"
        payload = json.loads(r.stdout.strip().splitlines()[-1])
        qa_root = paths.get("qa_root")
        run_id = paths.get("run_id")
        if payload.get('mode') != 'qa' or not qa_root or not run_id:
            return False, f"QA_BACKEND_CONFIG_CHECK_INVALID:{payload.get('mode')}"
        qa_run = os.path.realpath(os.path.join(str(qa_root), str(run_id)))
        bad = [
            {'key': k, 'value': v}
            for k, v in (payload.get('paths') or {}).items()
            if not _is_contained(v, qa_run)
        ]
        if bad:
            return False, f"QA_BACKEND_PATHS_NOT_CONTAINED:{bad}"
    except Exception as e:
        return False, f"QA_BACKEND_CONFIG_CHECK_ERROR:{e}"
    # model source read-only presence check (Piper only)
    for name in ("minhquang", "ngochuyen"):
        if not os.path.isfile(os.path.join(VOICE_ROOT, "models", "piper", name + ".onnx")):
            return False, f"MISSING_PIPER_MODEL:{name}"
        if not os.path.isfile(os.path.join(VOICE_ROOT, "models", "piper", name + ".onnx.json")):
            return False, f"MISSING_PIPER_CONFIG:{name}"
    return True, "ok"


def start():
    try:
        paths = _paths_or_raise()
    except VoiceServicePathError as e:
        out({"status": "error", "error": str(e), "code": "INVALID_PATH_CONFIG"})
        return 2
    port = int(os.environ.get("V2_VOICE_PORT", str(DEFAULT_PORT)))
    if paths["mode"] == "qa":
        allowed, reason = _qa_start_allowed(paths, port)
        if not allowed:
            out({"status": "blocked", "code": reason, "mode": "qa",
                 "reason": "QA worker start blocked by guard/condition",
                 "runRoot": paths["run_dir"], "stateFile": paths["state_file"], "logFile": paths["log_file"], "port": port})
            return 0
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
    # preserve explicit QA/path env for child
    for k in ("AMS_PATH_MODE","AMS_QA_ROOT","AMS_QA_RUN_ID","AMS_QA_ALLOW_WORKER_START","HF_HUB_OFFLINE","TRANSFORMERS_OFFLINE"):
        v = os.environ.get(k)
        if v is not None:
            env[k] = v
    flags = 0
    if os.name == "nt":
        flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | getattr(subprocess, "DETACHED_PROCESS", 0)
    with open(paths["log_file"], "a", encoding="utf-8", errors="replace") as handle:
        handle.write(f"\n=== start {now()} pid=manager port={port} mode={paths['mode']} ===\n")
        process = subprocess.Popen(
            [PYTHON, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", str(port), "--app-dir", BACKEND],
            cwd=BACKEND, env=env, stdin=subprocess.DEVNULL, stdout=handle, stderr=subprocess.STDOUT,
            creationflags=flags,
        )
    deadline = time.time() + 120
    last = None
    while time.time() < deadline:
        status_code, payload = health(port)
        if status_code == 200:
            state = {"schema": "v2-voice-service/1", "manager": "tools/m5_voice_service.py", "root": ROOT,
                     "backend": BACKEND, "python": PYTHON, "host": "127.0.0.1", "port": port, "pid": process.pid,
                     "signature": signature(port), "startedAt": now(), "health": HEALTH,
                     "pathMode": paths["mode"], "qaRoot": paths["qa_root"], "runId": paths["run_id"],
                     "stateFile": paths["state_file"], "logFile": paths["log_file"]}
            write_state(state, paths["state_file"])
            out({"status": "started", "pid": process.pid, "port": port, "health": payload})
            return 0
        last = payload
        if process.poll() is not None:
            break
        time.sleep(1)
    out({"status": "error", "error": "worker did not become healthy", "pid": process.pid, "port": port, "lastHealth": last, "log": paths["log_file"]})
    return 3


def stop():
    try:
        paths = _paths_or_raise()
    except VoiceServicePathError as e:
        out({"status": "error", "error": str(e), "code": "INVALID_PATH_CONFIG"})
        return 2
    state = read_state(paths["state_file"])
    if not state:
        out({"status": "nothing-to-stop", "mode": paths["mode"]})
        return 0
    # QA: allow stopping only an owned QA worker started by this manager for this QA state.
    if not owned(state):
        out({"status": "refused", "reason": "state does not match a V2-owned voice worker", "pid": state.get("pid"), "mode": paths["mode"]})
        return 4
    if paths["mode"] == "qa":
        # extra guard: only stop if state itself is QA-marked for same run root/file
        if state.get("pathMode") != "qa" or state.get("stateFile") != paths["state_file"]:
            out({"status": "refused", "reason": "QA stop refused: state does not match current QA run", "pid": state.get("pid")})
            return 4
    pid = int(state["pid"])
    result = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, text=True)
    try:
        os.remove(paths["state_file"])
    except FileNotFoundError:
        pass
    out({"status": "stopped", "pid": pid, "taskkill": result.returncode, "mode": paths["mode"]})
    return 0 if result.returncode == 0 else 5


def status():
    try:
        paths = _paths_or_raise()
    except VoiceServicePathError as e:
        out({"status": "error", "error": str(e), "code": "INVALID_PATH_CONFIG"})
        return 2
    state = read_state(paths["state_file"])
    if paths["mode"] == "qa":
        port = int((state or {}).get("port") or os.environ.get("V2_VOICE_PORT", "0") or 0)
        status_code, payload = (None, None)
        if port:
            status_code, payload = health(port)
        out({"mode": "qa", "state": state, "owned": owned(state), "port": port or None, "healthHttp": status_code, "health": payload,
             "blocked": not bool(state), "code": QA_WORKER_START_BLOCKED if not state else None,
             "stateFile": paths["state_file"], "logFile": paths["log_file"], "runRoot": paths["run_dir"]})
        return 0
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
