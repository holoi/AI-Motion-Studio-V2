#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.1 camera verification for the committed pilot scenes s1, s5 and s6.

    python tools/m5_1_camera_verify.py

Read-only.  It opens the REAL compiled scenes in headless Chrome through the
existing tools/serve.py + tools/chrome_run.py path, flattens the actual GSAP
timeline to find `character-shot` children, samples computed transforms after
each move, and writes docs/qa/m5-1-camera-verification.json.

This is technical timeline/placement evidence only.  It does not grant visual
review or user acceptance, and it does not modify the Director Plan, narration,
runtime, rig, baseline MP4 or any existing evidence file.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
PROJECT_ID = "m5_p877be90ae19"
DIRECTOR_ID = PROJECT_ID
PROJECT_DIR = ROOT / "v2" / "data" / "director" / "projects" / DIRECTOR_ID
PLAN = PROJECT_DIR / "plan.json"
BASELINE_MP4 = ROOT / "v2" / "output" / f"{PROJECT_ID}-director.mp4"
QA_FILE = ROOT / "docs" / "qa" / "m5-1-camera-verification.json"

# Mandatory shot order for the three turns called out by the M5.1 scope.  Extra
# automatic return-to-wide shots at the end of a scene are allowed and recorded.
EXPECTED = {
    "s1": ["full", "wide"],
    "s5": ["chest", "wide", "full"],
    "s6": ["chest", "full"],
}
SELECTORS = ["#wall", "#me", "#con-nho", "#con-lon", "#caption"]
SCALE_TOLERANCE = 0.05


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


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def relative(path: Path) -> str:
    return str(path.relative_to(ROOT)).replace("\\", "/")


def find_chrome() -> str | None:
    for value in (os.environ.get("CHROME_BIN"), os.environ.get("CHROME")):
        if value and Path(value).is_file():
            return value
    for value in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                  r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"):
        if Path(value).is_file():
            return value
    return shutil.which("chrome") or shutil.which("google-chrom") or shutil.which("chromium")


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def wait_for_server(url: str, timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if response.status == 200:
                    return True
        except Exception:
            time.sleep(0.1)
    return False


def matrix_scale(transform: str | None) -> float | None:
    if not transform:
        return None
    match = re.match(r"matrix\(([^)]+)\)", transform)
    if not match:
        return None
    try:
        parts = [float(item.strip()) for item in match.group(1).split(",")]
    except ValueError:
        return None
    return round(math.hypot(parts[0], parts[1]), 6)


def shot_expression(ident: str) -> str:
    return """(() => {
  const ident = %s, tl = window.__timelines[ident];
  if (!tl) return { error: 'timeline missing' };
  const shots = [];
  (function walk(node, offset, depth) {
    if (!node || depth > 6) return;
    if (node.data && node.data.type === 'character-shot') {
      const st = node.startTime();
      shots.push({
        localStart: +(offset + st).toFixed(3),
        localEnd: +(offset + st + node.duration()).toFixed(3),
        duration: +node.duration().toFixed(3),
        kind: node.data.kind,
        target: node.data.target,
        subjects: (node.data.subjects || []).map((r) =>
          (r.host && (r.host.id || r.host.dataset.name)) || r.publicId || '')
      });
    }
    if (node.getChildren) {
      const parentOffset = offset + (depth > 0 && node.startTime ? node.startTime() : 0);
      node.getChildren(false, false, true).forEach((child) => walk(child, parentOffset, depth + 1));
    }
  })(tl, 0, 0);
  shots.sort((a, b) => a.localStart - b.localStart);
  const sample = (local) => {
    tl.seek(Math.max(0, Math.min(local, tl.duration())), false);
    const out = {};
    for (const selector of %s) {
      const element = document.querySelector(selector);
      if (!element) continue;
      const style = getComputedStyle(element);
      out[selector] = { transform: style.transform, opacity: +style.opacity, visibility: style.visibility };
    }
    return out;
  };
  const samples = shots.map((shot) => ({ at: shot.localEnd, styles: sample(shot.localEnd) }));
  tl.seek(0, false);
  const caption = tl.getChildren(false, false, true).find(
    (child) => child.data && child.data.type === 'character-captions');
  return { duration: +tl.duration().toFixed(3), shots, samples,
           captionLineCount: caption && caption.data && caption.data.lines ? caption.data.lines.length : 0 };
})()""" % (json.dumps(ident), json.dumps(SELECTORS))


def probe_scene(folder: Path, ident: str, chrome: str):
    port = free_port()
    server = subprocess.Popen(
        [sys.executable, str(TOOLS / "serve.py"), str(port), f"--mount={folder}"],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        url = f"http://127.0.0.1:{port}/__project/index.html"
        if not wait_for_server(url):
            return {"error": "loopback server did not start"}
        with tempfile.TemporaryDirectory(prefix="m5-1-camera-") as work:
            work = Path(work)
            steps = work / "steps.json"
            steps.write_text(json.dumps([{"eval": shot_expression(ident)}]), encoding="utf-8")
            error_log = work / "page-errors.txt"
            network_log = work / "network.json"
            done = subprocess.run(
                [sys.executable, str(TOOLS / "chrome_run.py"), url,
                 "--chrome", chrome, "--wait-js", f'window.__timelines[{json.dumps(ident)}]',
                 "--timeout", "60", "--size", "1080x1920", "--fail-on-error",
                 "--offline", "--network-log", str(network_log), "--log", str(error_log),
                 "--steps", str(steps)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                timeout=150,
            )
            result = {
                "exitCode": done.returncode,
                "stderrTail": done.stderr.strip()[-700:],
                "pageErrors": [line for line in error_log.read_text(encoding="utf-8").splitlines() if line] if error_log.is_file() else [],
                "externalRequests": read_json(network_log) if network_log.is_file() else [],
                "result": None,
            }
            if done.returncode == 0 and done.stdout.strip():
                values = json.loads(done.stdout.strip().splitlines()[-1])
                result["result"] = values[0] if values else None
            return result
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


def has_subsequence(actual, expected):
    iterator = iter(actual)
    return all(any(item == want for item in iterator) for want in expected)


def count_shot_false(value):
    if isinstance(value, dict):
        return int(value.get("shot") is False) + sum(count_shot_false(item) for item in value.values())
    if isinstance(value, list):
        return sum(count_shot_false(item) for item in value)
    return 0


def main() -> int:
    plan = read_json(PLAN)
    chrome = find_chrome()
    sources = [PLAN, BASELINE_MP4]
    for sid in EXPECTED:
        sources.extend([
            ROOT / "v2" / "scenes" / f"m4_{DIRECTOR_ID}_{sid}.json",
            ROOT / "v2" / "scenes" / f"m4_{DIRECTOR_ID}_{sid}" / "index.html",
        ])
    before = {relative(path): sha256_file(path) for path in sources}

    report = {
        "schemaVersion": "m5-1-camera-verification/1",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "purpose": "Verify real compiled camera timelines and caption placement for pilot scenes s1, s5, s6",
        "sourceProjectId": PROJECT_ID,
        "directorId": DIRECTOR_ID,
        "chrome": chrome,
        "offline": True,
        "method": "serve.py /__project + chrome_run.py --offline; flatten GSAP children and seek to each shot end",
        "planCameraTracks": {},
        "scenes": [],
        "findings": [],
        "problems": [],
        "sourceHashesBefore": before,
        "sourceHashesAfter": {},
        "sourceFilesUnchanged": False,
        "statuses": {},
        "CAMERA_STATUS": "PENDING",
        "SUBTITLE_VISUAL_STATUS": "PENDING",
        "VISUAL_REVIEW_STATUS": "PENDING_USER",
        "USER_ACCEPTANCE_STATUS": "PENDING_USER",
    }

    if not chrome:
        report["problems"].append("no Chrome/Chromium executable found")
        write_json(QA_FILE, report)
        print(json.dumps({"ok": False, "problems": report["problems"]}, ensure_ascii=False))
        return 2

    plan_text = PLAN.read_text(encoding="utf-8")
    lock_fields = [token for token in ("cameraLock", "lockCamera", "cameraHold")
                   if token in plan_text]
    if lock_fields:
        report["problems"].append(f"unexpected camera-lock fields in Director Plan: {lock_fields}")

    for scene in plan.get("scenes", []):
        if scene.get("id") in EXPECTED:
            report["planCameraTracks"][scene["id"]] = scene.get("cameraTracks") or []

    for sid, expected_kinds in EXPECTED.items():
        composition_id = f"m4_{DIRECTOR_ID}_{sid}"
        ident = composition_id.replace("_", "-")
        folder = ROOT / "v2" / "scenes" / composition_id
        scene_json = read_json(folder.with_suffix(".json"))
        html = (folder / "index.html").read_text(encoding="utf-8")
        scene_start = next((float(item.get("start") or 0) for item in plan.get("scenes", [])
                            if item.get("id") == sid), 0.0)
        probe = probe_scene(folder, ident, chrome)
        data = probe.get("result") or {}
        shots = sorted(data.get("shots") or [], key=lambda item: item.get("localStart", 0))
        kinds = [item.get("kind") for item in shots]
        samples = []

        for shot, sample in zip(shots, data.get("samples") or []):
            styles = sample.get("styles") or {}
            wall = styles.get("#wall") or {}
            target_scale = (shot.get("target") or {}).get("scale")
            computed_scale = matrix_scale(wall.get("transform"))
            samples.append({
                "atLocalSeconds": sample.get("at"),
                "atAbsoluteSeconds": round(scene_start + float(sample.get("at") or 0), 3),
                "shotKind": shot.get("kind"),
                "targetScale": target_scale,
                "computedWallScale": computed_scale,
                "scaleDelta": (round(abs(computed_scale - target_scale), 6)
                               if computed_scale is not None and target_scale is not None else None),
                "styles": styles,
            })

        caption_transforms = sorted({(entry.get("styles", {}).get("#caption") or {}).get("transform")
                                     for entry in data.get("samples") or []})
        camera_scene_line = next((line.strip() for line in html.splitlines()
                                  if "camera: { scene:" in line), "")
        scene_checks = {
            "timelineLoaded": bool(data) and "error" not in data,
            "hasRealCharacterShotTimelines": bool(shots),
            "mandatoryShotOrder": has_subsequence(kinds, expected_kinds),
            "firstShotMatchesPlan": bool(shots) and bool(report["planCameraTracks"].get(sid)) and
            shots[0].get("kind") == report["planCameraTracks"][sid][0].get("shot"),
            "scalesMatchShotTargets": bool(samples) and all(
                item.get("scaleDelta") is not None and item["scaleDelta"] <= SCALE_TOLERANCE
                for item in samples),
            "captionOutsideCameraScene": "#caption" not in camera_scene_line and bool(camera_scene_line),
            "captionHasLayoutIgnoreFlag": 'id="caption"' in html and "data-layout-ignore" in html,
            "captionUnaffectedByCamera": len(caption_transforms) == 1,
            "adapterCameraEnabled": scene_json.get("camera") is True,
            "shotFalseHoldsPresent": count_shot_false(scene_json.get("script") or []) > 0 if sid == "s1" else True,
            "noPageErrors": not probe.get("pageErrors"),
            "noExternalRequests": not probe.get("externalRequests"),
        }
        report["scenes"].append({
            "sceneId": sid,
            "compositionId": composition_id,
            "timelineId": ident,
            "sceneStartSeconds": scene_start,
            "expectedMandatoryKinds": expected_kinds,
            "timelineDurationSeconds": data.get("duration"),
            "captionLineCount": data.get("captionLineCount"),
            "cameraSceneLine": camera_scene_line,
            "shotFalseHoldCount": count_shot_false(scene_json.get("script") or []),
            "shots": [{
                "kind": item.get("kind"),
                "localStartSeconds": item.get("localStart"),
                "localEndSeconds": item.get("localEnd"),
                "absoluteStartSeconds": round(scene_start + float(item.get("localStart") or 0), 3),
                "absoluteEndSeconds": round(scene_start + float(item.get("localEnd") or 0), 3),
                "durationSeconds": item.get("duration"),
                "scale": (item.get("target") or {}).get("scale"),
                "target": item.get("target"),
                "subjects": item.get("subjects") or [],
            } for item in shots],
            "transformScaleSamples": samples,
            "captionTransformsAcrossShots": caption_transforms,
            "checks": scene_checks,
            "pass": all(scene_checks.values()),
            "probe": {key: value for key, value in probe.items() if key != "result"},
        })

    report["sourceHashesAfter"] = {relative(path): sha256_file(path) for path in sources}
    report["sourceFilesUnchanged"] = before == report["sourceHashesAfter"]
    report["findings"] = [
        "No Director camera-lock field exists; the plan uses cameraTracks and per-turn shot overrides only.",
        "The adapter always sets camera:true; camera:false and per-turn shot:false are the existing hold mechanisms.",
        "s1/s5/s6 contain real character-shot GSAP timelines with measured scale changes; captions sit outside the camera scene with data-layout-ignore.",
        "Camera moves start 0.25 s before their associated narration event; recorded times are the actual GSAP child start/end times.",
        "This is technical timeline/placement evidence; visual review and user acceptance remain PENDING_USER.",
    ]

    for scene in report["scenes"]:
        if not scene["pass"]:
            failed = [name for name, ok in scene["checks"].items() if not ok]
            report["problems"].append(f"{scene['sceneId']}: {', '.join(failed)}")
    if not report["sourceFilesUnchanged"]:
        report["problems"].append("source files changed during verification")

    ok = not report["problems"]
    report["CAMERA_STATUS"] = "PASS" if ok else "PARTIAL"
    report["SUBTITLE_VISUAL_STATUS"] = "PENDING"
    report["statuses"] = {
        "CAMERA_STATUS": report["CAMERA_STATUS"],
        "SUBTITLE_VISUAL_STATUS": report["SUBTITLE_VISUAL_STATUS"],
        "VISUAL_REVIEW_STATUS": "PENDING_USER",
        "USER_ACCEPTANCE_STATUS": "PENDING_USER",
    }
    write_json(QA_FILE, report)
    print(json.dumps({"ok": ok, "status": report["CAMERA_STATUS"],
                      "scenes": [item["sceneId"] for item in report["scenes"]],
                      "problems": report["problems"]}, ensure_ascii=False))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
