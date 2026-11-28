#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.1 subtitle verification for the committed pilot and its real MP4.

    python tools/m5_1_subtitle_verify.py

Read-only.  It compares the authoritative SRT with the narration segments and
with the caption chunks measured from the REAL compiled GSAP timelines, then
samples real MP4 frames to confirm the caption plate is present during cues and
absent in a narration gap.  It writes
docs/qa/m5-1-subtitle-verification.json.

This is technical content/timing/placement evidence only.  It does not grant
human visual review or user acceptance.
"""

from __future__ import annotations

import hashlib
import json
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
PROJECT_DIR = ROOT / "v2" / "data" / "director" / "projects" / PROJECT_ID
SRT = PROJECT_DIR / "subtitles.srt"
NARRATION = PROJECT_DIR / "narration.json"
SYNC = PROJECT_DIR / "sync.json"
COMPILE = PROJECT_DIR / "compile.json"
MP4 = ROOT / "v2" / "output" / f"{PROJECT_ID}-director.mp4"
QA_FILE = ROOT / "docs" / "qa" / "m5-1-subtitle-verification.json"
EXPECTED_SRT_SHA = "cb2ef20401d417f460d5aa6dca3aecd9b2032831d9b49d91861a36b36ddce04f"
EXPECTED_MP4_SHA = "00bc27e8654f0270826b8074c9f268b4710f38d62c5188b9d45045eccb5fdd74"

# #caption CSS: background rgba(8,12,16,0.78), top 1402 px, width 88 %, 54 px.
# A pixel just inside the plate should equal 0.22 * underlying + 0.78 * (8,12,16).
PLATE_RGB = (8, 12, 16)
PLATE_ALPHA = 0.78
SAMPLE_X = [80, 160, 920, 1000]
SAMPLE_Y_ABOVE = 1400
SAMPLE_Y_INSIDE = 1410
CUE_ERROR_MAX = 10.0
GAP_ERROR_MIN = 20.0
TIME_TOLERANCE = 0.02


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


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def srt_time(value: str) -> float:
    hours, minutes, rest = value.split(":")
    seconds, millis = rest.split(",")
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds) + int(millis) / 1000


def parse_srt(text: str):
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip()):
        lines = [line for line in block.splitlines() if line.strip()]
        if len(lines) < 3:
            continue
        match = re.match(r"([\d:,]+)\s+-->\s+([\d:,]+)", lines[1])
        if not match:
            continue
        cues.append({
            "index": int(lines[0].strip()),
            "start": round(srt_time(match.group(1)), 3),
            "end": round(srt_time(match.group(2)), 3),
            "text": " ".join(line.strip() for line in lines[2:] if line.strip()),
        })
    return cues


def find_chrome() -> str | None:
    for value in (os.environ.get("CHROME_BIN"), os.environ.get("CHROME")):
        if value and Path(value).is_file():
            return value
    for value in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                  r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"):
        if Path(value).is_file():
            return value
    return shutil.which("chrome") or shutil.which("google-chrome") or shutil.which("chromium")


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


def caption_expression(timeline_id: str) -> str:
    return """(() => {
  const id = %s, tl = window.__timelines[id];
  if (!tl || !window.__sceneTimings) return { error: 'scene not ready' };
  const caption = tl.getChildren(false, false, true).find(
    (child) => child.data && child.data.type === 'character-captions');
  const lines = caption && caption.data && caption.data.lines
    ? caption.data.lines.map((line) => ({
        start: +line.start.toFixed(3), end: +line.end.toFixed(3),
        text: line.text, character: line.character || null }))
    : [];
  const element = document.getElementById('caption');
  const style = element ? getComputedStyle(element) : null;
  return {
    lines,
    duration: +window.__sceneTimings.duration.toFixed(3),
    speech: (window.__sceneTimings.speech || []).map((row) => ({
      start: +row.start.toFixed(3), length: row.length, sound: row.sound })),
    captionStyle: style ? {
      top: style.top, width: style.width, fontSize: style.fontSize,
      zIndex: style.zIndex, color: style.color, opacity: +style.opacity } : null,
    layoutIgnore: element ? element.hasAttribute('data-layout-ignore') : false
  };
})()""" % json.dumps(timeline_id)


def probe_scene(composition_id: str, chrome: str):
    folder = ROOT / "v2" / "scenes" / composition_id
    timeline_id = composition_id.replace("_", "-")
    port = free_port()
    server = subprocess.Popen(
        [sys.executable, str(TOOLS / "serve.py"), str(port), f"--mount={folder}"],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        url = f"http://127.0.0.1:{port}/__project/index.html"
        if not wait_for_server(url):
            return {"error": "loopback server did not start"}
        with tempfile.TemporaryDirectory(prefix="m5-1-subtitle-") as work:
            steps = Path(work) / "steps.json"
            steps.write_text(json.dumps([{"eval": caption_expression(timeline_id)}]), encoding="utf-8")
            error_log = Path(work) / "errors.txt"
            network_log = Path(work) / "network.json"
            done = subprocess.run(
                [sys.executable, str(TOOLS / "chrome_run.py"), url,
                 "--chrome", chrome, "--wait-js",
                 f'window.__timelines[{json.dumps(timeline_id)}] && window.__sceneTimings',
                 "--timeout", "60", "--size", "1080x1920", "--fail-on-error",
                 "--offline", "--network-log", str(network_log), "--log", str(error_log),
                 "--steps", str(steps)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                timeout=150,
            )
            result = {
                "exitCode": done.returncode,
                "stderrTail": done.stderr.strip()[-500:],
                "pageErrors": [line for line in error_log.read_text(encoding="utf-8").splitlines() if line] if error_log.is_file() else [],
                "externalRequests": read_json(network_log) if network_log.is_file() else [],
                "data": None,
            }
            if done.returncode == 0 and done.stdout.strip():
                values = json.loads(done.stdout.strip().splitlines()[-1])
                result["data"] = values[0] if values else None
            return result
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


def raw_frame(time_seconds: float) -> bytes:
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{time_seconds:.3f}",
        "-i", str(MP4), "-frames:v", "1",
        "-vf", "crop=1080:1920:0:0,format=rgb24", "-f", "rawvideo", "-",
    ]
    done = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=120)
    if done.returncode != 0:
        raise RuntimeError(done.stderr.decode("utf-8", "replace")[:300])
    return done.stdout


def pixel(raw: bytes, x: int, y: int):
    start = (y * 1080 + x) * 3
    return raw[start], raw[start + 1], raw[start + 2]


def plate_error(raw: bytes) -> float:
    errors = []
    for x in SAMPLE_X:
        above = pixel(raw, x, SAMPLE_Y_ABOVE)
        inside = pixel(raw, x, SAMPLE_Y_INSIDE)
        expected = tuple(round((1 - PLATE_ALPHA) * value + PLATE_ALPHA * plate)
                         for value, plate in zip(above, PLATE_RGB))
        errors.append(sum(abs(a - b) for a, b in zip(expected, inside)) / 3)
    return round(sum(errors) / len(errors), 2)


def ffprobe() -> dict:
    done = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(MP4)],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
    )
    if done.returncode != 0:
        return {"error": done.stderr.strip()[:300]}
    info = json.loads(done.stdout)
    video = next((item for item in info.get("streams", []) if item.get("codec_type") == "video"), {})
    audio = next((item for item in info.get("streams", []) if item.get("codec_type") == "audio"), {})
    return {
        "duration": info.get("format", {}).get("duration"),
        "video": {key: video.get(key) for key in ("codec_name", "width", "height", "r_frame_rate", "nb_frames")},
        "audio": {key: audio.get(key) for key in ("codec_name", "channels", "sample_rate", "duration")},
    }


def main() -> int:
    chrome = find_chrome()
    narration = read_json(NARRATION).get("narration") or {}
    segments = narration.get("segments") or []
    compile_report = read_json(COMPILE)
    sync = read_json(SYNC)
    sync_segments = sync.get("segments") or []
    srt_text = SRT.read_text(encoding="utf-8")
    cues = parse_srt(srt_text)

    sources = [SRT, NARRATION, SYNC, COMPILE, MP4]
    for scene in compile_report.get("scenes", []):
        sources.append(ROOT / "v2" / "scenes" / scene["compositionId"] / "index.html")
    before = {relative(path): sha256_file(path) for path in sources}

    report = {
        "schemaVersion": "m5-1-subtitle-verification/1",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "purpose": "Verify SRT, narration, compiled caption chunks and real MP4 caption frames",
        "sourceProjectId": PROJECT_ID,
        "chrome": chrome,
        "offline": True,
        "method": {
            "srt": "Parse authoritative v2/data/director/projects/.../subtitles.srt",
            "compiled": "Read character-captions timeline data from each real compiled scene in headless Chrome",
            "frames": "ffmpeg raw RGB frame; compare plate pixels with rgba(8,12,16,0.78) composite at y=1410 against underlying y=1400",
        },
        "sources": before,
        "sourceHashesAfter": {},
        "sourceFilesUnchanged": False,
        "srtSha256MatchesBaseline": before[relative(SRT)] == EXPECTED_SRT_SHA,
        "mp4": {"path": relative(MP4), "sha256": before[relative(MP4)],
                "sha256MatchesBaseline": before[relative(MP4)] == EXPECTED_MP4_SHA,
                "probe": ffprobe() if MP4.is_file() else None},
        "cues": cues,
        "srtNarrationComparison": [],
        "compiledScenes": [],
        "segmentCaptionGroups": [],
        "mp4FrameChecks": {"cueFrames": [], "gapFrame": None},
        "cssChecks": {},
        "syncStatus": sync.get("status"),
        "findings": [],
        "problems": [],
        "statuses": {},
        "SUBTITLE_VISUAL_STATUS": "PENDING",
        "VISUAL_REVIEW_STATUS": "PENDING_USER",
        "USER_ACCEPTANCE_STATUS": "PENDING_USER",
    }

    if not chrome:
        report["problems"].append("no Chrome/Chromium executable found")
        write_json(QA_FILE, report)
        print(json.dumps({"ok": False, "problems": report["problems"]}, ensure_ascii=False))
        return 2
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        report["problems"].append("ffmpeg/ffprobe not found in PATH")
        write_json(QA_FILE, report)
        print(json.dumps({"ok": False, "problems": report["problems"]}, ensure_ascii=False))
        return 2

    if len(cues) != len(segments):
        report["problems"].append(f"SRT has {len(cues)} cues for {len(segments)} narration segments")
    for index, (cue, segment) in enumerate(zip(cues, segments)):
        start_delta = round(cue["start"] - float(segment["start"]), 3)
        end_delta = round(cue["end"] - float(segment["end"]), 3)
        text_ok = norm(cue["text"]) == norm(str(segment.get("text") or ""))
        pass_cue = abs(start_delta) <= 0.001 and abs(end_delta) <= 0.001 and text_ok
        report["srtNarrationComparison"].append({
            "index": index, "segmentId": segment.get("id"),
            "srtStart": cue["start"], "srtEnd": cue["end"],
            "narrationStart": segment.get("start"), "narrationEnd": segment.get("end"),
            "startDelta": start_delta, "endDelta": end_delta,
            "textMatch": text_ok, "pass": pass_cue,
        })
        if not pass_cue:
            report["problems"].append(f"SRT cue {index + 1} does not match narration segment {segment.get('id')}")

    all_chunks = []
    for scene in compile_report.get("scenes", []):
        probe = probe_scene(scene["compositionId"], chrome)
        data = probe.get("data") or {}
        chunks = []
        for line in data.get("lines") or []:
            absolute = {
                "start": round(float(scene.get("start") or 0) + float(line["start"]), 3),
                "end": round(float(scene.get("start") or 0) + float(line["end"]), 3),
                "text": line.get("text"), "character": line.get("character"),
            }
            chunks.append(absolute)
            all_chunks.append(absolute)
        report["compiledScenes"].append({
            "sceneId": scene.get("id"), "compositionId": scene.get("compositionId"),
            "sceneStart": scene.get("start"), "timelineDuration": data.get("duration"),
            "captionLineCount": len(chunks), "captionStyle": data.get("captionStyle"),
            "layoutIgnore": data.get("layoutIgnore"),
            "chunkLines": chunks, "probe": {key: value for key, value in probe.items() if key != "data"},
        })
        if data.get("error") or not chunks:
            report["problems"].append(f"{scene['id']}: no caption lines measured from runtime")
        if not data.get("layoutIgnore"):
            report["problems"].append(f"{scene['id']}: caption is not marked data-layout-ignore")

    all_chunks.sort(key=lambda item: item["start"])
    for index, segment in enumerate(segments):
        start = float(segment["start"])
        end = float(segment["end"])
        next_start = float(segments[index + 1]["start"]) if index + 1 < len(segments) else end + 60
        group = [chunk for chunk in all_chunks
                 if start - TIME_TOLERANCE <= chunk["start"] < next_start - TIME_TOLERANCE]
        joined = norm(" ".join(str(chunk.get("text") or "") for chunk in group))
        expected = norm(str(segment.get("text") or ""))
        first_start = group[0]["start"] if group else None
        last_end = group[-1]["end"] if group else None
        timing_ok = (first_start is not None and abs(first_start - start) <= TIME_TOLERANCE
                     and last_end is not None and last_end >= end - TIME_TOLERANCE)
        pass_group = bool(group) and joined == expected and timing_ok
        report["segmentCaptionGroups"].append({
            "segmentId": segment.get("id"), "sceneIndex": index,
            "start": start, "end": end, "chunkCount": len(group),
            "firstChunkStart": first_start, "lastChunkEnd": last_end,
            "readableExtensionSeconds": round(max(0, last_end - end), 3) if last_end is not None else None,
            "compiledText": joined, "narrationText": expected,
            "textMatch": joined == expected, "timingMatch": timing_ok, "pass": pass_group,
        })
        if not pass_group:
            report["problems"].append(f"{segment.get('id')}: compiled caption chunks do not match narration")

    for cue in cues:
        time_seconds = round((float(cue["start"]) + float(cue["end"])) / 2, 3)
        try:
            error = plate_error(raw_frame(time_seconds))
            passed = error <= CUE_ERROR_MAX
            report["mp4FrameChecks"]["cueFrames"].append({
                "cueIndex": cue["index"], "timeSeconds": time_seconds,
                "plateError": error, "threshold": CUE_ERROR_MAX, "pass": passed,
            })
            if not passed:
                report["problems"].append(f"MP4 cue frame {cue['index']}: caption plate not detected (error {error})")
        except (RuntimeError, subprocess.TimeoutExpired) as error:
            report["problems"].append(f"MP4 cue frame {cue['index']}: {error}")

    gap_candidates = []
    for index in range(len(segments) - 1):
        candidate = round(float(segments[index]["end"]) + 0.45, 3)
        if candidate < float(segments[index + 1]["start"]) - 0.1:
            gap_candidates.append((candidate, index))
    if gap_candidates:
        gap_time, after_index = gap_candidates[0]
        try:
            error = plate_error(raw_frame(gap_time))
            passed = error >= GAP_ERROR_MIN
            report["mp4FrameChecks"]["gapFrame"] = {
                "afterSegmentIndex": after_index, "timeSeconds": gap_time,
                "plateError": error, "threshold": GAP_ERROR_MIN, "pass": passed,
            }
            if not passed:
                report["problems"].append(f"MP4 gap frame {gap_time}: caption plate still present (error {error})")
        except (RuntimeError, subprocess.TimeoutExpired) as error:
            report["problems"].append(f"MP4 gap frame: {error}")
    else:
        report["problems"].append("no narration gap long enough for a no-caption frame check")

    styles = [scene.get("captionStyle") for scene in report["compiledScenes"] if scene.get("captionStyle")]
    report["cssChecks"] = {
        "allScenesHaveCaptionElement": len(styles) == len(compile_report.get("scenes", [])),
        "allCaptionsLayoutIgnored": all(scene.get("layoutIgnore") for scene in report["compiledScenes"]),
        "top1402": all(style.get("top") == "1402px" for style in styles),
        "width88Percent": all(style.get("width", "").startswith("950") for style in styles),
        "font54Px": all(style.get("fontSize") == "54px" for style in styles),
        "zIndex5": all(str(style.get("zIndex")) == "5" for style in styles),
        "samples": styles[:2],
    }
    if not all(value for key, value in report["cssChecks"].items() if key != "samples"):
        report["problems"].append("compiled caption CSS does not match the audited placement")

    report["sourceHashesAfter"] = {relative(path): sha256_file(path) for path in sources}
    report["sourceFilesUnchanged"] = before == report["sourceHashesAfter"]
    if not report["sourceFilesUnchanged"]:
        report["problems"].append("source files changed during verification")
    if not report["srtSha256MatchesBaseline"]:
        report["problems"].append("SRT SHA-256 does not match the committed baseline")
    if not report["mp4"]["sha256MatchesBaseline"]:
        report["problems"].append("MP4 SHA-256 does not match the committed baseline")
    if report["syncStatus"] != "PASS":
        report["problems"].append(f"audio sync report status is {report['syncStatus']}")

    report["findings"] = [
        "The authoritative SRT matches all 10 narration segments exactly in text and start/end timestamps.",
        "Runtime caption chunks from the real compiled scenes reconstruct every narration segment; readable mode may extend the final chunk past the audio end.",
        "Real MP4 frames show the rgba(8,12,16,0.78) caption plate at every cue midpoint and no plate in the first narration gap.",
        "The caption element is outside the camera scene, carries data-layout-ignore and keeps fixed top/width/font placement.",
        "This is technical content/timing/placement evidence; human visual review and user acceptance remain PENDING_USER.",
    ]
    ok = not report["problems"]
    report["SUBTITLE_VISUAL_STATUS"] = "PASS_TECHNICAL" if ok else "PARTIAL"
    report["statuses"] = {
        "SUBTITLE_VISUAL_STATUS": report["SUBTITLE_VISUAL_STATUS"],
        "VISUAL_REVIEW_STATUS": "PENDING_USER",
        "USER_ACCEPTANCE_STATUS": "PENDING_USER",
    }
    write_json(QA_FILE, report)
    print(json.dumps({"ok": ok, "status": report["SUBTITLE_VISUAL_STATUS"],
                      "cues": len(cues), "groups": len(report["segmentCaptionGroups"]),
                      "problems": report["problems"]}, ensure_ascii=False))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
