#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5.1 offline browser QA for the unified V2 pages.

    python tools/m5_browser_qa.py --base http://127.0.0.1:8300 --pid <project-id>

Every page at 1366x768, 1440x900 and 1920x1080 must set window.__m5Ready,
produce no uncaught page error, make no external request while Chrome DNS/proxy
is denied, show no `[object Object]`, and have no horizontal overflow. This is
a technical/layout check, not visual or user acceptance. The original M5
evidence file is left untouched; this tool writes M5.1 evidence by default.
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
DEFAULT_VIEWPORTS = "1366x768,1440x900,1920x1080"


def evaluate_expression():
    return (
        "JSON.stringify({"
        "ready: window.__m5Ready || null,"
        " metrics: {"
        "innerWidth: window.innerWidth, innerHeight: window.innerHeight,"
        "scrollWidth: document.documentElement.scrollWidth,"
        "bodyScrollWidth: document.body ? document.body.scrollWidth : 0,"
        "horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth + 2,"
        "objectText: (document.body && document.body.innerText || '').includes('[object Object]')"
        "},"
        " state: window.__voiceState || window.__timelineState || window.__renderState || null"
        "})"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8300")
    parser.add_argument("--chrome", default=os.environ.get("CHROME") or
                        r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    parser.add_argument("--evidence", default=os.path.join(ROOT, "docs", "qa", "m5-1-browser-qa.json"))
    parser.add_argument("--screenshots", default=os.path.join(ROOT, "docs", "qa", "screenshots", "m5-1"))
    parser.add_argument("--viewports", default=DEFAULT_VIEWPORTS)
    parser.add_argument("--pid", default="", help="open every page with this real active project")
    args = parser.parse_args()
    base = args.base.rstrip("/")
    viewports = [item.strip() for item in args.viewports.split(",") if item.strip()]
    os.makedirs(args.screenshots, exist_ok=True)

    results = []
    for viewport in viewports:
        for name, path in PAGES:
            url = path + (("?" if "?" not in path else "&") + "pid=" + args.pid if args.pid else "")
            stem = name + "-" + viewport.replace("x", "×")
            log = os.path.join(args.screenshots, stem + ".errors.txt")
            network = os.path.join(args.screenshots, stem + ".network.json")
            screenshot = os.path.join(args.screenshots, stem + ".png")
            command = [
                sys.executable, os.path.join(ROOT, "tools", "chrome_run.py"), base + url,
                "--chrome", args.chrome, "--wait-js", "window.__m5Ready",
                "--eval", evaluate_expression(), "--timeout", "90",
                "--size", viewport, "--offline", "--log", log,
                "--network-log", network, "--screenshot", screenshot,
            ]
            done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=180)
            payload = None
            if done.returncode == 0 and done.stdout.strip():
                try:
                    payload = json.loads(json.loads(done.stdout.strip().splitlines()[-1]))
                except (ValueError, IndexError, TypeError):
                    payload = {"raw": done.stdout.strip()[:300]}
            ready = (payload or {}).get("ready")
            metrics = (payload or {}).get("metrics") or {}
            state = (payload or {}).get("state")
            errors = open(log, encoding="utf-8", errors="replace").read().splitlines() if os.path.isfile(log) else []
            external = []
            if os.path.isfile(network):
                try:
                    external = json.load(open(network, encoding="utf-8"))
                except (ValueError, OSError):
                    external = [{"invalidLog": True}]
            shot = open(screenshot, "rb").read() if os.path.isfile(screenshot) else b""
            ok = (
                done.returncode == 0 and isinstance(ready, dict) and ready.get("page") == name
                and not errors and not external and len(shot) > 1000
                and metrics.get("horizontalOverflow") is False
                and metrics.get("objectText") is False
                and int(metrics.get("innerWidth") or 0) == int(viewport.split("x")[0])
                and int(metrics.get("innerHeight") or 0) == int(viewport.split("x")[1])
            )
            if args.pid and name not in ("index", "projects", "settings"):
                ok = ok and (ready or {}).get("project") == args.pid
            item = {
                "page": name, "url": url, "viewport": viewport, "pass": ok,
                "exitCode": done.returncode, "ready": ready, "metrics": metrics, "state": state,
                "pageErrors": errors, "externalRequests": external,
                "screenshot": os.path.relpath(screenshot, ROOT).replace("\\", "/"),
                "screenshotBytes": len(shot),
                "screenshotSha256": hashlib.sha256(shot).hexdigest() if shot else None,
                "stderr": done.stderr.strip()[:400],
            }
            results.append(item)
            print(("PASS" if ok else "FAIL"), name, viewport,
                  json.dumps(ready or {}, ensure_ascii=True)[:160],
                  "errors=" + str(len(errors)), "external=" + str(len(external)),
                  "overflow=" + str(metrics.get("horizontalOverflow")))

    failed = [f'{item["page"]}@{item["viewport"]}' for item in results if not item["pass"]]
    report = {
        "status": "PASS" if not failed else "FAIL",
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "baseUrl": base,
        "chrome": args.chrome,
        "offline": True,
        "isolationScope": "process-scoped Chrome DNS/proxy denial; not host firewall isolation",
        "projectId": args.pid or None,
        "viewports": viewports,
        "assertion": ("Every page at every viewport must report window.__m5Ready, have no page error, "
                      "no external request, no horizontal overflow, no `[object Object]`, and a screenshot."),
        "acceptanceNote": "Technical/layout evidence only. It does not promote visual review or user acceptance.",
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
