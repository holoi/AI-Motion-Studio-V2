#!/usr/bin/env python3
"""Prove the QA voice worker is fully stopped: PID, ports, child processes."""
import json
import os
import socket
import subprocess
from pathlib import Path

EVID = Path(__file__).resolve().parents[1]
REPO = Path(r"D:\AI-Motion-Studio-V2")
PID = 16200
PORTS = (18141, 8130)


def port_open(port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1.0)
    try:
        return sock.connect_ex(("127.0.0.1", port)) == 0
    finally:
        sock.close()


def python_processes_matching(*needles):
    script = (
        "Get-CimInstance Win32_Process | "
        "Where-Object { $_.Name -match 'python' -and ("
        + " -or ".join(f"$_.CommandLine -like '*{needle}*'" for needle in needles)
        + ") } | Select-Object ProcessId,ParentProcessId,Name,CommandLine | ConvertTo-Json -Depth 3"
    )
    out = subprocess.run(["powershell", "-NoProfile", "-Command", script],
                         capture_output=True, text=True, timeout=60)
    text = (out.stdout or "").strip()
    if not text:
        return []
    data = json.loads(text)
    return data if isinstance(data, list) else [data]


def port_owners(port):
    out = subprocess.run(["netstat", "-ano"], capture_output=True, text=True, timeout=30)
    rows = []
    for line in (out.stdout or "").splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[1].endswith(f":{port}") and parts[3].upper() == "LISTENING":
            rows.append({"local": parts[1], "pid": int(parts[4])})
    return rows


def service_status():
    env = dict(os.environ)
    env.update({
        "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8",
        "AMS_PATH_MODE": "qa", "AMS_QA_ROOT": r"D:\AMS_QA_STAGE1B3",
        "AMS_QA_RUN_ID": "20261211-194039-full-qa", "V2_VOICE_PORT": "18141",
    })
    out = subprocess.run(["python", str(REPO / "tools" / "m5_voice_service.py"), "status"],
                         capture_output=True, text=True, timeout=60, env=env)
    return json.loads((out.stdout or "").strip())


def main():
    before = json.loads((EVID / "WORKER_STATUS_BEFORE_STOP.json").read_text(encoding="utf-8"))
    stop = json.loads((EVID / "WORKER_STOP_RAW.json").read_text(encoding="utf-8"))
    after = service_status()
    tasklist = subprocess.run(["tasklist", "/FI", f"PID eq {PID}", "/FO", "CSV", "/NH"],
                              capture_output=True, text=True, timeout=30)
    pid_lines = [line for line in (tasklist.stdout or "").splitlines() if line.strip()]
    pid_alive = not any("No tasks are running" in line for line in pid_lines)
    ports = {str(port): {"open": port_open(port), "owners": port_owners(port)} for port in PORTS}
    processes = python_processes_matching("18141", "20261211-194039-full-qa")

    checks = {
        "start_was_owned": bool(before.get("owned")) and (before.get("state") or {}).get("pid") == PID,
        "stop_reported_stopped": stop.get("status") == "stopped" and stop.get("pid") == PID,
        "taskkill_exit_zero": stop.get("taskkill") == 0,
        "pid_not_alive": not pid_alive,
        "qa_port_closed": not ports["18141"]["open"] and not ports["18141"]["owners"],
        "production_port_8130_closed": not ports["8130"]["open"] and not ports["8130"]["owners"],
        "no_matching_python_processes": len(processes) == 0,
        "service_manager_state_cleared": after.get("state") is None and after.get("owned") is False,
    }
    result = {
        "gate": "worker-lifecycle",
        "manager": "tools/m5_voice_service.py",
        "pid": PID,
        "port": 18141,
        "mode": "qa",
        "qa_run_root": r"D:\AMS_QA_STAGE1B3\20261211-194039-full-qa",
        "status_before_stop": before,
        "stop_result": stop,
        "status_after_stop": after,
        "pid_check": {"alive": pid_alive, "tasklist": pid_lines},
        "ports": ports,
        "matching_python_processes": processes,
        "checks": checks,
        "pass": all(checks.values()),
    }
    (EVID / "WORKER_LIFECYCLE.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["pass"], "checks": checks, "pid_check": result["pid_check"],
                      "ports": {k: v["open"] for k, v in ports.items()},
                      "processes": processes}, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
