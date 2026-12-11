#!/usr/bin/env python3
"""Pre-release: isolated 1280x720 landscape render for the compact caption fix.

Reuses the Stage 1B.3 Gate C audio task read-only. Writes projects, compositions,
renders and evidence only under the new QA/evidence run roots.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(r"D:\AI-Motion-Studio-V2")
OLD_QA = Path(r"D:\AMS_QA_STAGE1B3\20261211-194039-full-qa")
OLD_EVID = REPO / "docs" / "qa" / "stage-1b3-production-integration" / "20261211-194039-full-qa"
RUN_ID = "20261211-202112-pre-release-landscape"
QA_RUN = Path(r"D:\AMS_QA\AI-Motion-Studio-V2\stage-1b3-pre-release") / RUN_ID
EVID = Path(__file__).resolve().parents[1]
TASK_ID = (OLD_EVID / "GATE_C_TASK_ID.txt").read_text(encoding="utf-8").strip()
HYPERFRAMES = Path(os.environ["LOCALAPPDATA"]) / "npm-cache" / "_npx" / "56d07fea2d9f6f1f" / "node_modules" / "hyperframes" / "bin" / "hyperframes.mjs"

sys.path.insert(0, str(REPO / "tools"))
import v2_director as d  # noqa: E402


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def isolate():
    qa_paths = {
        "PROJECTS": str(QA_RUN / "v2" / "data" / "director" / "projects"),
        "DIRECTOR_ROOT": str(QA_RUN / "v2" / "data" / "director"),
        "COMPOSITIONS": str(QA_RUN / "v2" / "scenes"),
        "SCENE_AUDIO": str(QA_RUN / "v2" / "scenes" / "audio"),
        "RENDER_DIR": str(QA_RUN / "v2" / "render" / "director"),
        "OUTPUT": str(QA_RUN / "v2" / "output"),
        "TAO_ROOT": str(OLD_QA / "modules" / "voice" / "data" / "audio"),
    }
    for key, value in qa_paths.items():
        setattr(d, key, value)
        if key != "TAO_ROOT":
            Path(value).mkdir(parents=True, exist_ok=True)
    d.DIRECTOR_JOBS = str(QA_RUN / "v2" / "render" / "director" / "jobs")
    Path(d.DIRECTOR_JOBS).mkdir(parents=True, exist_ok=True)

    def qa_render_output_rel(ident, mark):
        target = QA_RUN / "v2" / "output" / f"{ident}-director-v2-{str(mark)[:12]}.mp4"
        return os.path.relpath(target, REPO).replace("\\", "/")

    def qa_hyperframes_command(scene_rel, output_rel):
        mjs = str(HYPERFRAMES).replace('"', "")
        return ('call "%HF_BAT%" && cd /d "%HF_ROOT%" && ' +
                f'node "{mjs}" render "%HF_SCENE%" -o "%HF_OUTPUT%" --fps 30 --strict')

    d.render_output_rel = qa_render_output_rel
    d._hyperframes_command = qa_hyperframes_command

    src_bg = REPO / "v2" / "data" / "backgrounds"
    dst_bg = QA_RUN / "v2" / "data" / "backgrounds"
    dst_bg.mkdir(parents=True, exist_ok=True)
    for name in ("living-room.svg", "kitchen.svg", "yard.svg", "yard-vertical.svg", "street.svg", "village.svg"):
        src = src_bg / name
        if src.is_file():
            shutil.copyfile(src, dst_bg / name)
    return qa_paths


def plan_for(project):
    narration = project["narration"]
    segments = {item["id"]: item for item in narration["segments"]}
    scene2_start = round(float(segments["seg_3"]["start"]), 6)
    end = round(float(narration["duration"]), 6)
    xs = [330, 950]
    height_px = 520

    def character(instance, asset, face, x):
        return {"instance": instance, "assetId": asset, "snapshotRef": "live", "x": x,
                "height": height_px, "faces": face}

    def action(action_id, at, character_id, action, duration):
        return {"id": action_id, "at": round(float(at), 3), "character": character_id,
                "action": action, "duration": duration}

    plan = {
        "schemaVersion": d.SCHEMA_VERSION,
        "projectId": project["id"],
        "name": "Pre-release landscape caption check",
        "catalogHash": d.catalog_hash(),
        "narrationRef": {"audioSha256": (narration.get("audio") or {}).get("sha256"),
                         "duration": narration.get("duration")},
        "totalDuration": end,
        "orientation": "landscape",
        "resolution": {"width": 1280, "height": 720},
        "fps": 30,
        "captions": True,
        "casting": [
            {"instance": "an", "characterId": "young_man", "snapshotRef": "live",
             "characterType": "human", "rigFamily": "humanoid"},
            {"instance": "binh", "characterId": "young_woman", "snapshotRef": "live",
             "characterType": "human", "rigFamily": "humanoid"},
        ],
        "scenes": [
            {
                "id": "s1", "start": 0, "end": scene2_start, "background": "living-room",
                "characters": [character("an", "young_man", "binh", xs[0]),
                               character("binh", "young_woman", "an", xs[1])],
                "dialogueSegments": [
                    {"segmentId": "seg_0", "character": "binh", "talking": True},
                    {"segmentId": "seg_1", "character": "an", "talking": True},
                    {"segmentId": "seg_2", "character": "binh", "talking": True},
                ],
                "actions": [
                    action("s1_wave", float(segments["seg_1"]["end"]) + 0.55, "an", "wave", 2.25),
                ],
                "transitions": [],
            },
            {
                "id": "s2", "start": scene2_start, "end": end, "background": "kitchen",
                "characters": [character("an", "young_man", "binh", xs[0]),
                               character("binh", "young_woman", "an", xs[1])],
                "dialogueSegments": [
                    {"segmentId": "seg_3", "character": "an", "talking": True},
                    {"segmentId": "seg_4", "character": "binh", "talking": True},
                    {"segmentId": "seg_5", "character": "an", "talking": True},
                ],
                "actions": [
                    action("s2_nod", scene2_start + 0.20, "binh", "nod", 1.4),
                    action("s2_point", float(segments["seg_3"]["end"]) + 0.55, "an", "point", 2.05),
                ],
                "transitions": [{"type": "cut"}],
            },
        ],
    }
    for scene in plan["scenes"]:
        for item in scene.get("actions", []):
            if item["at"] < scene["start"]:
                item["at"] = round(scene["start"] + 0.1, 3)
            if item["at"] + item["duration"] > scene["end"] - 0.05:
                item["at"] = round(max(scene["start"], scene["end"] - item["duration"] - 0.1), 3)
    return plan


def probe_media(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-500:])
    data = json.loads(out.stdout)
    video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    audio = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    return {
        "format": data.get("format") or {},
        "video": {k: video.get(k) for k in ("codec_name", "width", "height", "r_frame_rate", "avg_frame_rate",
                                            "nb_frames", "pix_fmt", "duration", "start_time")},
        "audio": {k: audio.get(k) for k in ("codec_name", "sample_rate", "channels", "duration",
                                            "start_time", "bit_rate")},
    }


def decode_check(path, log_path):
    result = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"],
                            capture_output=True, text=True, timeout=300)
    log_path.write_text((result.stdout or "") + (result.stderr or ""), encoding="utf-8")
    return result.returncode == 0, (result.stderr or "").strip()


def extract_frames(mp4, out_dir, narration):
    out_dir.mkdir(parents=True, exist_ok=True)
    points = []
    for segment in narration.get("segments") or []:
        mid = (float(segment["start"]) + float(segment["end"])) / 2
        points.append((f"{segment['id']}_mid", mid))
    points.append(("tail", max(0.0, float(narration.get("duration") or 0) - 0.5)))
    frames = []
    for name, at in points:
        target = out_dir / f"{name}.png"
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{at:.3f}",
                        "-i", str(mp4), "-frames:v", "1", str(target)], check=True, timeout=120)
        frames.append({"name": name, "at": round(at, 3), "file": target.name})
    sheet = out_dir / "contact_sheet.jpg"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(mp4),
                    "-vf", "fps=1/2,scale=320:180,tile=4x3", "-frames:v", "1", str(sheet)],
                   check=True, timeout=120)
    return frames, sheet


def caption_geometry(layout, width, height):
    font = float(layout.get("fontSize") or 44)
    padding = float(layout.get("padding") or 10)
    lines = int(layout.get("maxLines") or 2)
    box_h = font * 1.25 * lines + padding * 2
    box_w = width * float(layout.get("widthPercent") or 72) / 100
    margins = layout.get("safeMargins") or {}
    if layout.get("orientation") == "vertical":
        top = height * float(layout.get("topPercent") or 83) / 100
        bottom = top + box_h
    else:
        inset = max(round(height * float(layout.get("bottomPercent") or 5) / 100),
                    round(float(margins.get("bottom") or 0)))
        bottom = height - inset
        top = bottom - box_h
    left = (width - box_w) / 2
    right = left + box_w
    safe = (top >= float(margins.get("top") or 0)
            and bottom <= height - float(margins.get("bottom") or 0)
            and left >= float(margins.get("left") or 0)
            and width - right >= float(margins.get("right") or 0))
    return {
        "widthPercent": layout.get("widthPercent"),
        "fontSize": font,
        "maxLines": lines,
        "estimatedBoxHeight": round(box_h, 1),
        "estimatedTop": round(top, 1),
        "estimatedBottom": round(bottom, 1),
        "estimatedLeft": round(left, 1),
        "estimatedRight": round(right, 1),
        "frameWidth": width,
        "frameHeight": height,
        "bottomInset": round(height - bottom, 1),
        "declaredBottomSafeMargin": margins.get("bottom"),
        "insideFrame": top >= 0 and bottom <= height and left >= 0 and right <= width,
        "safeAreaRespected": safe,
    }


def main():
    isolate()
    spec = {"project_id": "s1b3_pre_release_landscape_20261211",
            "name": "Pre-release landscape 1280x720", "orientation": "landscape",
            "resolution": (1280, 720)}
    result = {"runId": RUN_ID, "qaRoot": str(QA_RUN), "evidenceRoot": str(EVID),
              "taskId": TASK_ID, "taskAudioSource": str(OLD_QA / "modules" / "voice" / "data" / "audio" / TASK_ID),
              "taskAudioReused": True, "ttsRerun": False, "stages": {}}

    payload = {"id": spec["project_id"], "name": spec["name"], "orientation": spec["orientation"],
               "resolution": {"width": 1280, "height": 720}, "fps": 30}
    project, error = d.create_project(payload)
    if error == "project already exists":
        project = d.load_project(spec["project_id"])
        error = None if project else "project exists but cannot be loaded"
    result["stages"]["create_project"] = {"error": error}
    if error:
        write_json(EVID / "RENDER_RESULT.json", result)
        print(json.dumps({"pass": False, "stage": "create_project", "error": error}))
        return 2

    imported, error = d.import_source(spec["project_id"], TASK_ID)
    result["stages"]["import_source"] = {"error": error}
    if error:
        write_json(EVID / "RENDER_RESULT.json", result)
        print(json.dumps({"pass": False, "stage": "import_source", "error": error}))
        return 3

    project = d.load_project(spec["project_id"])
    plan = plan_for(project)
    write_json(EVID / "LANDSCAPE_PLAN.json", plan)
    verdict, error = d.validate_project_plan(spec["project_id"], plan, persist=True)
    result["stages"]["validate"] = {"error": error, "ok": bool((verdict or {}).get("ok"))}
    if error or not (verdict or {}).get("ok"):
        write_json(EVID / "RENDER_RESULT.json", result)
        print(json.dumps({"pass": False, "stage": "validate", "error": error, "verdict": verdict},
                         ensure_ascii=False))
        return 4

    compiled, compile_error = d.compile_project(spec["project_id"], force=True,
                                                log=lambda msg: print("COMPILE " + str(msg)))
    sync = d.read_json(str(Path(d.project_dir(spec["project_id"])) / "sync.json"), {})
    timing_ok = all(row.get("status") == "PASS" for scene in (compiled or {}).get("scenes", [])
                    for row in (scene.get("actionTiming") or []))
    result["stages"]["compile"] = {"error": compile_error, "ok": bool((compiled or {}).get("ok")),
                                   "sync": sync.get("status"), "action_timing_pass": timing_ok}
    if compile_error or not (compiled or {}).get("ok") or sync.get("status") != "PASS" or not timing_ok:
        write_json(EVID / "RENDER_RESULT.json", result)
        print(json.dumps({"pass": False, "stage": "compile", "error": compile_error,
                          "sync": sync.get("status"), "timing": timing_ok,
                          "errors": (compiled or {}).get("errors")}, ensure_ascii=False))
        return 5

    rendered, render_error = d.render_project(spec["project_id"], force=True,
                                              log=lambda msg: print("RENDER " + str(msg)))
    result["stages"]["render"] = {"error": render_error, "ok": bool((rendered or {}).get("ok"))}
    if render_error or not (rendered or {}).get("ok"):
        write_json(EVID / "RENDER_RESULT.json", result)
        print(json.dumps({"pass": False, "stage": "render", "error": render_error, "render": rendered},
                         ensure_ascii=False))
        return 6

    output = Path(rendered["outputAbs"])
    renders = EVID / "renders"
    renders.mkdir(exist_ok=True)
    copy_mp4 = renders / "PRE_RELEASE_landscape_1280x720.mp4"
    shutil.copyfile(output, copy_mp4)
    media = probe_media(output)
    write_json(EVID / "VIDEO_PROBE_LANDSCAPE.json", media)
    decode_ok, decode_error = decode_check(output, EVID / "DECODE.log")
    frames, sheet = extract_frames(output, EVID / "frames", project["narration"])

    builds = {}
    html_checks = {}
    for scene_id in ("s1", "s2"):
        ident = d.scene_identity(spec["project_id"], scene_id)
        build = d.read_json(str(Path(d.COMPOSITIONS) / ident / "build.json"), {}) or {}
        layout = build.get("captionLayout") or {}
        html = (Path(d.COMPOSITIONS) / ident / "index.html").read_text(encoding="utf-8")
        builds[scene_id] = {"compositionId": ident, "captionLayout": layout,
                            "duration": build.get("duration"), "boundary": build.get("boundary"),
                            "indexSha256": build.get("indexSha256")}
        html_checks[scene_id] = {
            "caption_css_present": "#caption" in html and "position: absolute" in html,
            "caption_width_24": "width: 24.00%;" in html,
            "caption_bottom_48": "bottom: 48px;" in html,
            "caption_font_30": "font: 600 30px/1.25" in html,
            "caption_centered": "transform: translateX(-50%)" in html,
            "max_chars_42": bool(re.search(r"maxChars:\s*42", html)),
        }

    resolution = spec["resolution"]
    geometry = {sid: caption_geometry(item["captionLayout"], *resolution)
                for sid, item in builds.items()}
    narration_duration = float((project.get("narration") or {}).get("duration") or 0)
    video = media["video"]
    audio = media["audio"]
    render_timeline = (rendered or {}).get("timeline") or {}
    render_verify = (rendered or {}).get("verify") or {}
    expected_frames = int(render_timeline.get("videoFrames") or render_verify.get("videoFrames") or 0)
    actual_frames = int(video.get("nb_frames") or 0)
    duration = float((media.get("format") or {}).get("duration") or 0)

    checks = {
        "render_ok": True,
        "decode_clean": decode_ok,
        "video_codec_h264": video.get("codec_name") == "h264",
        "resolution_1280x720": (video.get("width"), video.get("height")) == resolution,
        "fps_30": video.get("r_frame_rate") in ("30/1", "30"),
        "audio_codec_aac": audio.get("codec_name") == "aac",
        "audio_mono": audio.get("channels") == 1,
        "render_timeline_pass": render_timeline.get("status") == "PASS",
        "frame_count_matches_render_timeline": expected_frames > 0 and actual_frames == expected_frames,
        "duration_matches_narration": abs(duration - narration_duration) <= 0.04,
        "caption_layouts_compact": all(
            item["captionLayout"].get("widthPercent") == 24
            and item["captionLayout"].get("fontSize") == 30
            and item["captionLayout"].get("maxLines") == 3
            and item["captionLayout"].get("orientation") == "landscape"
            for item in builds.values()),
        "caption_css_applied": all(all(values.values()) for values in html_checks.values()),
        "caption_boxes_inside_frame": all(item["insideFrame"] for item in geometry.values()),
        "caption_boxes_respect_safe_area": all(item["safeAreaRespected"] for item in geometry.values()),
        "caption_bottom_inset_at_least_48": all(item["bottomInset"] >= 48 for item in geometry.values()),
        "caption_centered_between_marks": all(
            item["estimatedLeft"] >= 330 and item["estimatedRight"] <= 950
            for item in geometry.values()),
        "frames_created": all((EVID / "frames" / item["file"]).is_file() for item in frames),
        "contact_sheet_created": sheet.is_file() and sheet.stat().st_size > 0,
    }

    result.update({
        "projectId": spec["project_id"],
        "output": str(output),
        "evidenceMp4": str(copy_mp4),
        "mp4Sha256": sha256(copy_mp4),
        "mp4Bytes": copy_mp4.stat().st_size,
        "media": media,
        "renderTimeline": render_timeline,
        "frameAccounting": {"actual": actual_frames, "renderTimeline": expected_frames,
                            "narrationTimes30": round(narration_duration * 30, 4)},
        "decode": {"ok": decode_ok, "error": decode_error},
        "sceneBuilds": builds,
        "htmlChecks": html_checks,
        "captionGeometry": geometry,
        "frames": frames,
        "contactSheet": str(sheet),
        "checks": checks,
        "pass": all(checks.values()),
        "visualReview": "PENDING_USER",
        "audioListeningReview": "PENDING_USER (audio reused from Gate C)",
    })
    write_json(EVID / "RENDER_RESULT.json", result)
    print(json.dumps({"pass": result["pass"], "checks": checks, "size": resolution,
                      "frames": actual_frames, "duration": duration,
                      "geometry": geometry, "htmlChecks": html_checks,
                      "mp4": str(copy_mp4)}, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 8


if __name__ == "__main__":
    raise SystemExit(main())
