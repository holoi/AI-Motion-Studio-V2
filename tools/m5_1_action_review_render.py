#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.1 Action Review MP4: real runtime actions with seek-safe timestamp overlay.

The video is rendered through the existing tools/reel.py --timestamp-overlay path.
It does not change the baseline Action Review evidence, the pilot MP4, the
Director Plan, narration, runtime, rig or HyperFrames.

    python tools/m5_1_action_review_render.py

Outputs:
  evidence/m5-1-animation-quality/action-review/action-review-young_man.mp4
  docs/qa/m5-1-action-review-render.json
  docs/qa/m5-1-action-timing-report.json
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import m5_action_review as mar  # noqa: E402
import v2_director as vd  # noqa: E402

SCHEMA_VERSION = "m5-1-action-review-render/1"
EVIDENCE = ROOT / "evidence" / "m5-1-animation-quality" / "action-review"
QA_FILE = ROOT / "docs" / "qa" / "m5-1-action-review-render.json"
TIMING_FILE = ROOT / "docs" / "qa" / "m5-1-action-timing-report.json"
WORK = EVIDENCE / "reel-work"
CHARACTER = "young_man"
LABELS = [
    "idle", "walk", "face right → front", "lookAt", "nod", "shake",
    "ponder", "phoneUp → explain → phoneDown", "wipeTears", "wave",
]
# Review rows use short action keys; catalog IDs are in v2/data/catalog.json.
ACTION_KEY = {label: key for key, label in mar.PRIMARY_ROW.items()}


def read_json(path: Path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.replace(temp, path)


def clean_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def environment(chrome: str, bin_dir: Path):
    env = dict(os.environ)
    env.update({
        "CHROME": chrome,
        "CHROME_BIN": chrome,
        "HYPERFRAMES_VERSION": mar.HYPERFRAMES_EXPECTED,
        "HYPERFRAMES_NO_TELEMETRY": "1",
        "DO_NOT_TRACK": "1",
        "npm_config_offline": "true",
        "npm_config_prefer_offline": "true",
        "npm_config_no_audit": "true",
        "npm_config_update_notifier": "false",
    })
    if os.name != "nt":
        return env, {}
    bin_dir.mkdir(parents=True, exist_ok=True)
    npx_path, npx_note = mar.ensure_shim(bin_dir, "npx", mar.NPX_SHIM_SOURCE)
    sh_path, sh_note = mar.ensure_shim(bin_dir, "sh", mar.SH_SHIM_SOURCE)
    prefixes = [str(item) for item in (
        Path(os.environ.get("GIT_BIN", r"C:\Program Files\Git\bin")),
        Path(r"C:\Program Files\Git\usr\bin"),
        bin_dir,
    ) if (item / ("npx.exe" if item == bin_dir else "sh.exe")).is_file()]
    prefixes = [str(bin_dir)] if npx_path and sh_path else prefixes
    env["PATH"] = os.pathsep.join(prefixes + [env.get("PATH", "")])
    return env, {"npx.exe": npx_note, "sh.exe": sh_note}


def qualification_rows(review_slots):
    review = read_json(ROOT / "docs" / "qa" / "m5-1-action-review.json")
    catalog = vd.action_qualification()
    matrix = {item.get("action"): item for item in review.get("reviewMatrix", [])
              if isinstance(item, dict) and item.get("action")}
    rows = []
    for slot in review_slots:
        label = slot["label"]
        key = ACTION_KEY.get(label, label)
        meta = matrix.get(key) or {}
        measured = next((row for row in review.get("measurements", [])
                         if isinstance(row, dict) and row.get("action") == key
                         and row.get("characterId") == CHARACTER
                         and row.get("variant") == "primary-action"), {})
        catalog_entry = catalog["byId"].get(key) or {}
        rows.append({
            "index": slot["index"],
            "actionLabel": label,
            "reviewKey": key,
            "character": slot["character"],
            "reelSlotStartSeconds": round(float(slot["slotStart"]), 3),
            "reelSlotEndSeconds": round(float(slot["slotEnd"]), 3),
            "reelActionStartSeconds": round(float(slot["actionStart"]), 3),
            "reelActionEndSeconds": round(float(slot["actionEnd"]), 3),
            "reelMeasuredDurationSeconds": round(float(slot["measuredDuration"]), 3),
            "baselineMeasuredDurationSeconds": measured.get("durationSeconds"),
            "runtimeMethod": measured.get("method") or meta.get("exactRuntimeMethod"),
            "runtimeMethodEvidence": meta.get("runtimeMethodEvidence") or {},
            "stance": catalog_entry.get("stance") or {},
            "prop": measured.get("requirements", {}).get("heldProps") or [],
            "seatProp": measured.get("requirements", {}).get("seatProp"),
            "target": measured.get("requirements", {}).get("target"),
            "partner": measured.get("requirements", {}).get("partner"),
            "compatibility": catalog_entry.get("compatibility") or {},
            "status": meta.get("status") or "runtime-verified / visual-pending",
            "visualApproved": False,
        })
    return rows


def main() -> int:
    started = time.time()
    chrome = mar.find_chrome()
    report = {
        "schemaVersion": SCHEMA_VERSION,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "purpose": "Action Review MP4 with generic action/character/measured-time overlay",
        "character": CHARACTER,
        "selectedLabels": LABELS,
        "tool": "tools/reel.py --timestamp-overlay --render",
        "offlineEnvironment": True,
        "hyperframesVersion": mar.HYPERFRAMES_EXPECTED,
        "chrome": chrome,
        "windowsShims": {},
        "exitCode": None,
        "ok": False,
        "movie": None,
        "timings": None,
        "overlay": None,
        "actions": [],
        "error": None,
        "ACTION_REVIEW_RENDER_STATUS": "PENDING",
        "ACTION_QUALIFICATION_STATUS": "RUNTIME_VERIFIED_VISUAL_PENDING",
        "VISUAL_REVIEW_STATUS": "PENDING_USER",
        "USER_ACCEPTANCE_STATUS": "PENDING_USER",
    }
    if not chrome:
        report["error"] = "no Chrome/Chromium executable found"
        write_json(QA_FILE, report)
        print(json.dumps({"ok": False, "error": report["error"]}, ensure_ascii=False))
        return 2

    clean_dir(WORK)
    env, shims = environment(chrome, EVIDENCE / "bin")
    report["windowsShims"] = shims
    if shutil.which("npx", path=env.get("PATH")) is None:
        report["error"] = "npx not found after shim setup"
        write_json(QA_FILE, report)
        print(json.dumps({"ok": False, "error": report["error"]}, ensure_ascii=False))
        return 2

    command = [sys.executable, str(TOOLS / "reel.py"), CHARACTER, "--only", ",".join(LABELS),
               "-o", str(WORK), "--timestamp-overlay", "--render"]
    report["command"] = [str(item) for item in command]
    log = EVIDENCE / "render-log.txt"
    try:
        done = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=900)
        report["exitCode"] = done.returncode
        report["seconds"] = round(time.time() - started, 2)
        log.write_text(
            "COMMAND: " + " ".join(command) + "\n\nSTDOUT:\n" + done.stdout + "\n\nSTDERR:\n" + done.stderr,
            encoding="utf-8",
        )
        report["stdoutTail"] = done.stdout.strip()[-1400:]
        report["stderrTail"] = done.stderr.strip()[-1400:]
        source = WORK / f"reel-{CHARACTER}" / f"reel-{CHARACTER}.mp4"
        if done.returncode != 0 or not source.is_file():
            report["error"] = f"reel.py exit {done.returncode}; movie present={source.is_file()}"
            write_json(QA_FILE, report)
            print(json.dumps({"ok": False, "error": report["error"], "stderr": report["stderrTail"]}, ensure_ascii=False))
            return 2
        target = EVIDENCE / f"action-review-{CHARACTER}.mp4"
        shutil.copy2(source, target)
        report["movie"] = mar.artifact_record(target, str(target.relative_to(ROOT)).replace("\\", "/"))
    except (OSError, subprocess.TimeoutExpired) as error:
        report["error"] = f"reel.py could not complete: {error}"
        write_json(QA_FILE, report)
        print(json.dumps({"ok": False, "error": report["error"]}, ensure_ascii=False))
        return 2

    timings_path = WORK / f"reel-{CHARACTER}" / "timings.json"
    timings = read_json(timings_path)
    review_slots = timings.get("reviewSlots") or []
    html = (WORK / f"reel-{CHARACTER}" / "index.html").read_text(encoding="utf-8")
    report["timings"] = {
        "path": str(timings_path.relative_to(ROOT)).replace("\\", "/"),
        "durationSeconds": timings.get("duration"),
        "slotCount": len(timings.get("turns") or []),
        "timestampOverlayFlag": timings.get("timestampOverlay"),
        "leadSeconds": timings.get("lead"),
        "tailSeconds": timings.get("tail"),
    }
    report["overlay"] = {
        "htmlHasStampClass": 'class="stamp"' in html,
        "htmlHasMeasuredLabel": "measured " in html and "s · clip " in html,
        "seekSafe": "tl.set(parts, { visibility: 'visible' }, start)" in html
        and "set(parts, { visibility: 'hidden' }, end)" in html,
        "showsActionNameCharacterAndTimes": bool(review_slots) and all(
            slot.get("label") and slot.get("character") and slot.get("actionEnd") > slot.get("actionStart")
            for slot in review_slots),
    }
    report["actions"] = qualification_rows(review_slots)
    timing_report = {
        "schemaVersion": "m5-1-action-timing-report/1",
        "generatedAt": report["generatedAt"],
        "source": str(QA_FILE.relative_to(ROOT)).replace("\\", "/"),
        "movie": report["movie"],
        "character": CHARACTER,
        "method": "Real VGCharacter.sequence() GSAP duration measured in headless Chrome, rendered through tools/reel.py",
        "actions": report["actions"],
        "visualReviewStatus": "PENDING_USER",
    }
    write_json(TIMING_FILE, timing_report)

    problems = []
    if {slot["label"] for slot in review_slots} != set(LABELS):
        problems.append("rendered labels do not match the selected pilot-serving action list")
    if len(review_slots) != len(LABELS):
        problems.append(f"{len(review_slots)} rendered slots for {len(LABELS)} selected labels")
    if not all(report["overlay"].values()):
        problems.append("timestamp overlay is missing action/character/measured times or seek-safe visibility")
    if any(not row["runtimeMethodEvidence"].get("qualification") or row["visualApproved"] for row in report["actions"]):
        problems.append("action qualification row is missing runtime evidence or incorrectly marked visual-approved")
    report["problems"] = problems
    report["ok"] = not problems and bool(report["movie"])
    report["ACTION_REVIEW_RENDER_STATUS"] = "PASS" if report["ok"] else "PARTIAL"
    report["elapsedSeconds"] = round(time.time() - started, 2)
    write_json(QA_FILE, report)
    print(json.dumps({"ok": report["ok"], "status": report["ACTION_REVIEW_RENDER_STATUS"],
                      "actions": len(report["actions"]), "problems": problems,
                      "movie": report["movie"]["path"] if report["movie"] else None}, ensure_ascii=False))
    return 0 if report["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
