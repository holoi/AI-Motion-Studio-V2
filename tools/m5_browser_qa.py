#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5 offline browser QA for the unified V2 pages.

    python tools/m5_browser_qa.py --base http://127.0.0.1:8301

Every page must set window.__m5Ready, produce no uncaught page error, make no
external request while Chrome DNS/proxy is denied, and produce a screenshot.
This is a technical/layout check, not visual or user acceptance.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = (
    ("index", "/v2/index.html"),
    ("projects", "/v2/projects.html"),
    ("script", "/v2/script.html"),
    ("voice", "/v2/voice.html"),
    ("timeline", "/v2/timeline.html"),
    ("director", "/v2/director.html"),
    ("render", "/v2/render.html"),
    ("outputs", "/v2/outputs.html"),
    ("settings", "/v2/settings.html"),
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8301")
    parser.add_argument("--chrome", default=os.environ.get("CHROME") or
                        r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    parser.add_argument("--evidence", default=os.path.join(ROOT, "docs", "qa", "m5-browser-qa.json"))
    parser.add_argument("--screenshots", default=os.path.join(ROOT, "docs", "qa", "screenshots"))
    args = parser.parse_args()
    base = args.base.rstrip("/")
    os.makedirs(args.screenshots, exist_ok=True)

    results = []
    for name, path in PAGES:
        log = os.path.join(args.screenshots, name + ".errors.txt")
        network = os.path.join(args.screenshots, name + ".network.json")
        screenshot = os.path.join(args.screenshots, name + ".png")
        command = [
            sys.executable, os.path.join(ROOT, "tools", "chrome_run.py"), base + path,
            "--chrome", args.chrome, "--wait-js", "window.__m5Ready",
            "--eval", "JSON.stringify(window.__m5Ready)", "--timeout", "90",
            "--size", "1440x900", "--offline", "--log", log,
            "--network-log", network, "--screenshot", screenshot,
        ]
        done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=150)
        ready = None
        if done.returncode == 0 and done.stdout.strip():
            try:
                ready = json.loads(json.loads(done.stdout.strip().splitlines()[-1]))
            except (ValueError, IndexError):
                ready = {"raw": done.stdout.strip()[:300]}
        errors = open(log, encoding="utf-8").read().splitlines() if os.path.isfile(log) else []
        external = []
        if os.path.isfile(network):
            try:
                external = json.load(open(network, encoding="utf-8"))
            except ValueError:
                external = [{"invalidLog": True}]
        shot = open(screenshot, "rb").read() if os.path.isfile(screenshot) else b""
        ok = (done.returncode == 0 and isinstance(ready, dict) and ready.get("page") == name
              and not errors and not external and len(shot) > 1000)
        item = {
            "page": name, "url": path, "pass": ok, "exitCode": done.returncode,
            "ready": ready, "pageErrors": errors, "externalRequests": external,
            "screenshot": os.path.relpath(screenshot, ROOT).replace("\\", "/"),
            "screenshotBytes": len(shot),
            "screenshotSha256": hashlib.sha256(shot).hexdigest() if shot else None,
            "stderr": done.stderr.strip()[:400],
        }
        results.append(item)
        print(("PASS" if ok else "FAIL"), name,
              json.dumps(ready or {}, ensure_ascii=False)[:220],
              "errors=" + str(len(errors)), "external=" + str(len(external)))

    failed = [item["page"] for item in results if not item["pass"]]
    report = {
        "status": "PASS" if not failed else "FAIL",
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "baseUrl": base,
        "chrome": args.chrome,
        "offline": True,
        "isolationScope": "process-scoped Chrome DNS/proxy denial; not host firewall isolation",
        "assertion": "Every page must report window.__m5Ready, have no page error, no external request, and produce a screenshot.",
        "pages": results,
        "failed": failed,
    }
    temporary = args.evidence + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.replace(temporary, args.evidence)
    print(json.dumps({"status": report["status"], "pages": len(results), "failed": failed,
                      "evidence": os.path.relpath(args.evidence, ROOT).replace("\\", "/")},
                     ensure_ascii=False))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
