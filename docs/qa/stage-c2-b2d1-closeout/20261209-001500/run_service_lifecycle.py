"""C2-B2D.1 final non-inference QA service lifecycle proof (ASCII-only runner)."""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
OUT = HERE / "TEST_LOGS" / "service_lifecycle_final.json"
SERVICE = str(ROOT / "tools" / "m5_voice_service.py")


def port_free(port):
    s = socket.socket()
    s.settimeout(0.3)
    try:
        s.connect(("127.0.0.1", port))
        return False
    except Exception:
        return True
    finally:
        s.close()


def pid_alive(pid):
    cmd = (
        "if (Get-Process -Id %d -ErrorAction SilentlyContinue) "
        "{ 'ALIVE' } else { 'DEAD' }" % int(pid)
    )
    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command", cmd],
        capture_output=True, text=True, timeout=30,
    )
    return "ALIVE" in (r.stdout or "")


port = None
for candidate in range(18133, 18140):
    if candidate != 8130 and port_free(candidate):
        port = candidate
        break
if port is None:
    OUT.write_text(json.dumps({"status": "BLOCKED", "reason": "no free port"}, indent=2), encoding="utf-8")
    print("BLOCKED no free port")
    sys.exit(2)

qa_root = Path(os.environ.get("TEMP", os.environ.get("TMP", "."))) / (
    "AMS_QA_CLOSEOUT_FINAL_%d" % int(time.time())
)
qa_root.mkdir(parents=True, exist_ok=False)
run_id = "run_closeout_final"

env = os.environ.copy()
env.update({
    "AMS_PATH_MODE": "qa",
    "AMS_QA_ROOT": str(qa_root),
    "AMS_QA_RUN_ID": run_id,
    "AMS_QA_ALLOW_WORKER_START": "1",
    "V2_VOICE_PORT": str(port),
    "HF_HUB_OFFLINE": "1",
    "TRANSFORMERS_OFFLINE": "1",
    "PYTHONDONTWRITEBYTECODE": "1",
})

result = {"port": port, "qa_root": str(qa_root), "run_id": run_id}

start = subprocess.run(
    [sys.executable, SERVICE, "start"],
    cwd=str(ROOT), capture_output=True, text=True, env=env, timeout=180,
)
result["start"] = {"rc": start.returncode, "stdout": start.stdout, "stderr": start.stderr}
if start.returncode != 0:
    result["status"] = "START_FAILED"
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("START_FAILED", start.returncode)
    sys.exit(3)

try:
    status = subprocess.run(
        [sys.executable, SERVICE, "status"],
        cwd=str(ROOT), capture_output=True, text=True, env=env, timeout=60,
    )
    result["status_cmd"] = {"rc": status.returncode, "stdout": status.stdout, "stderr": status.stderr}
    try:
        status_payload = json.loads(status.stdout.strip().splitlines()[-1])
    except Exception:
        status_payload = {}
    result["owned"] = status_payload.get("owned")
    result["health_http_status"] = status_payload.get("healthHttp")

    with urllib.request.urlopen("http://127.0.0.1:%d/tts/health" % port, timeout=10) as r:
        result["health"] = {"code": r.status, "body": json.loads(r.read().decode("utf-8"))}
finally:
    stop = subprocess.run(
        [sys.executable, SERVICE, "stop"],
        cwd=str(ROOT), capture_output=True, text=True, env=env, timeout=60,
    )
    result["stop"] = {"rc": stop.returncode, "stdout": stop.stdout, "stderr": stop.stderr}
    stop_payload = {}
    try:
        stop_payload = json.loads(stop.stdout.strip().splitlines()[-1])
    except Exception:
        pass
    pid = stop_payload.get("pid")
    time.sleep(1.5)
    result["pid"] = pid
    result["pid_alive_after_stop"] = pid_alive(pid) if pid else None
    result["port_open_after_stop"] = not port_free(port)
    result["state_file_exists_after_stop"] = (
        qa_root / run_id / "run" / "voice-service.json"
    ).exists()

checks = {
    "start_rc_zero": result.get("start", {}).get("rc") == 0,
    "owned_true": result.get("owned") is True,
    "health_200": result.get("health", {}).get("code") == 200,
    "stop_rc_zero": result.get("stop", {}).get("rc") == 0,
    "pid_dead_after_stop": result.get("pid_alive_after_stop") is False,
    "port_closed_after_stop": result.get("port_open_after_stop") is False,
}
result["checks"] = checks
result["status"] = "PASS" if all(checks.values()) else "FAIL"
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({
    "status": result["status"],
    "port": port,
    "owned": result.get("owned"),
    "health": result.get("health", {}).get("code"),
    "stop_rc": result.get("stop", {}).get("rc"),
    "pid": result.get("pid"),
    "pid_alive_after_stop": result.get("pid_alive_after_stop"),
    "port_open_after_stop": result.get("port_open_after_stop"),
    "qa_root": str(qa_root),
}, ensure_ascii=True))
sys.exit(0 if result["status"] == "PASS" else 4)
