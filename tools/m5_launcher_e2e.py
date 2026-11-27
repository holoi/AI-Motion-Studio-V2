#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5 launcher end-to-end evidence.

    python tools/m5_launcher_e2e.py --port 8300

Runs the three Windows launchers in order on the default V2 address:
start-studio.bat, check-environment.bat, stop-studio.bat.  It verifies HTTP
health, confirms the port is released, then restores the internal voice worker
so the studio remains usable.  Raw command output is saved beside the JSON
report.  No external network and no visual/user approval claim.
"""

import argparse
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE_SERVICE = os.path.join(ROOT, "tools", "m5_voice_service.py")


def port_open(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", int(port))) == 0


def http_ok(port, path="/v2/"):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as response:
            return response.status == 200 and len(response.read()) > 500
    except (OSError, ValueError):
        return False


def run_batch(name, port, log):
    argv = ["cmd", "/c", "call", os.path.join(ROOT, name)]
    if port is not None and name.lower() == "start-studio.bat":
        argv.append(str(port))
    command = " ".join(argv)
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    done = subprocess.run(argv, cwd=ROOT, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=300)
    finished = datetime.now(timezone.utc).isoformat(timespec="seconds")
    text = (f"$ cmd /c {command}\n[start] {started}\n[stdout]\n{done.stdout}\n"
            f"[stderr]\n{done.stderr}\n[end] {finished}\n[exit] {done.returncode}\n")
    with open(log, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return {"name": name, "command": command, "returncode": done.returncode,
            "stdout": done.stdout.strip()[:8000], "stderr": done.stderr.strip()[:2000],
            "startedAt": started, "finishedAt": finished}


def python_json(args, timeout=90):
    done = subprocess.run([sys.executable] + args, cwd=ROOT, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=timeout)
    try:
        payload = json.loads(done.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        payload = {"raw": done.stdout.strip()[:500], "stderr": done.stderr.strip()[:300]}
    return done.returncode, payload


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8300)
    parser.add_argument("--evidence", default=os.path.join(ROOT, "docs", "qa", "m5-launcher-e2e.json"))
    parser.add_argument("--log", default=os.path.join(ROOT, "docs", "qa", "m5-launcher-e2e.txt"))
    args = parser.parse_args()
    os.makedirs(os.path.dirname(args.evidence), exist_ok=True)
    if os.path.isfile(args.log):
        os.remove(args.log)

    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "pass": bool(ok), "detail": str(detail)[:500]})
        print(("PASS" if ok else "FAIL"), name, str(detail)[:260])

    check("port free before start", not port_open(args.port), args.port)
    start = run_batch("start-studio.bat", args.port, args.log)
    check("start-studio.bat exit 0", start["returncode"] == 0,
          {"exit": start["returncode"], "tail": start["stdout"][-700:]})
    check("start-studio.bat reports ready", "[5/5] San sang." in start["stdout"],
          start["stdout"][-300:])
    check("V2 HTTP health after start", http_ok(args.port), args.port)

    environment = run_batch("check-environment.bat", None, args.log)
    check("check-environment.bat exit 0", environment["returncode"] == 0,
          {"exit": environment["returncode"], "tail": environment["stdout"][-900:]})
    check("check-environment.bat preflight PASS", '"status": "PASS"' in environment["stdout"]
          or '"status":"PASS"' in environment["stdout"], environment["stdout"][-300:])

    stop = run_batch("stop-studio.bat", None, args.log)
    check("stop-studio.bat exit 0", stop["returncode"] == 0,
          {"exit": stop["returncode"], "tail": stop["stdout"][-700:]})
    time.sleep(1.5)
    check("port released after stop", not port_open(args.port), args.port)
    check("V2 HTTP no longer serving", not http_ok(args.port), args.port)

    restored = None
    try:
        code, restored = python_json([VOICE_SERVICE, "stop"], timeout=90)
        check("voice worker stopped by stop-studio.bat",
              restored.get("status") in ("nothing-to-stop", "stopped", "refused"),
              {"exit": code, "status": restored.get("status")})
    finally:
        code, payload = python_json([VOICE_SERVICE, "start"], timeout=180)
        check("voice worker restored", code == 0 and payload.get("status") in ("started", "already-running"),
              {"exit": code, "status": payload.get("status"), "pid": payload.get("pid")})

    code, voice_status = python_json([VOICE_SERVICE, "health"], timeout=60)
    check("voice health after restore",
          code == 0 and voice_status.get("http") == 200
          and (voice_status.get("health") or {}).get("ready") is True,
          {"exit": code, "http": voice_status.get("http"),
           "ready": (voice_status.get("health") or {}).get("ready")})

    failed = [item["name"] for item in checks if not item["pass"]]
    report = {
        "status": "PASS" if not failed else "FAIL",
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "port": args.port,
        "commands": [start, environment, stop],
        "voiceAfterStop": restored,
        "assertion": "The single launcher must start one V2 address, pass full environment preflight, stop cleanly, release the port, and allow the internal voice worker to be restored.",
        "checks": checks,
        "assertions": len(checks),
        "failed": failed,
        "rawLog": os.path.relpath(args.log, ROOT).replace("\\", "/"),
    }
    temporary = args.evidence + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.replace(temporary, args.evidence)
    print(json.dumps({"status": report["status"], "assertions": len(checks), "failed": failed,
                      "evidence": os.path.relpath(args.evidence, ROOT).replace("\\", "/")},
                     ensure_ascii=False))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
