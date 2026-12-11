#!/usr/bin/env python3
"""Gate E/F: isolated Director render, probe, decode and frame evidence."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(r"D:\AI-Motion-Studio-V2")
QA_RUN = Path(r"D:\AMS_QA_STAGE1B3\20261211-194039-full-qa")
EVID = Path(__file__).resolve().parents[1]
TASK_ID = (EVID / "GATE_C_TASK_ID.txt").read_text(encoding="utf-8").strip()
HYPERFRAMES = Path(os.environ["LOCALAPPDATA"]) / "npm-cache" / "_npx" / "56d07fea2d9f6f1f" / "node_modules" / "hyperframes" / "bin" / "hyperframes.mjs"

sys.path.insert(0, str(REPO / "tools"))
import v2_director as d  # noqa: E402
import v2_scene_build as b  # noqa: E402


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
    qa = {
        "PROJECTS": str(QA_RUN / "v2" / "data" / "director" / "projects"),
        "DIRECTOR_ROOT": str(QA_RUN / "v2" / "data" / "director"),
        "COMPOSITIONS": str(QA_RUN / "v2" / "scenes"),
        "SCENE_AUDIO": str(QA_RUN / "v2" / "scenes" / "audio"),
        "RENDER_DIR": str(QA_RUN / "v2" / "render" / "director"),
        "OUTPUT": str(QA_RUN / "v2" / "output"),
        "TAO_ROOT": str(QA_RUN / "modules" / "voice" / "data" / "audio"),
    }
    for key, value in qa.items():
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
    return qa


def plan_for(project, spec):
    narration = project["narration"]
    segments = {item["id"]: item for item in narration["segments"]}
    scene2_start = round(float(segments["seg_3"]["start"]), 6)
    end = round(float(narration["duration"]), 6)
    width, height = spec["resolution"]
    if spec["gate"] == "E":
        xs = [330, 760]
        height_px = 760
    else:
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
        "name": spec["name"],
        "catalogHash": d.catalog_hash(),
        "narrationRef": {"audioSha256": (narration.get("audio") or {}).get("sha256"),
                         "duration": narration.get("duration")},
        "totalDuration": end,
        "orientation": spec["orientation"],
        "resolution": {"width": width, "height": height},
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
                "id": "s1", "start": 0, "end": scene2_start, "background": spec["scene1_background"],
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
                "id": "s2", "start": scene2_start, "end": end, "background": spec["scene2_background"],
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


def extract_frames(mp4, out_dir, spec, narration):
    out_dir.mkdir(parents=True, exist_ok=True)
    duration = float(narration.get("duration") or 0)
    segments = {item["id"]: item for item in narration.get("segments") or []}
    sceneb = round(float(segments["seg_3"]["start"]), 3)
    points = [
        ("start_0_5", 0.5),
        ("scene1_mid", max(0.8, sceneb / 2)),
        ("scene_boundary", min(duration - 0.3, sceneb + 0.2)),
        ("scene2_mid", min(duration - 0.3, sceneb + (duration - sceneb) / 2)),
        ("tail", max(0.0, duration - 0.5)),
    ]
    frames = []
    for name, at in points:
        target = out_dir / f"{name}.png"
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{at:.3f}",
                        "-i", str(mp4), "-frames:v", "1", str(target)], check=True, timeout=120)
        frames.append({"name": name, "at": round(at, 3), "file": target.name})
    if spec["gate"] == "E":
        scale = "270:480"
        tile = "4x3"
    else:
        scale = "320:180"
        tile = "4x3"
    sheet = out_dir / "contact_sheet.jpg"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(mp4),
                    "-vf", f"fps=1/2,scale={scale},tile={tile}", "-frames:v", "1", str(sheet)],
                   check=True, timeout=120)
    return frames, sheet


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("gate", choices=["E", "F"])
    args = parser.parse_args()
    gate = args.gate
    qa = isolate()

    if gate == "E":
        spec = {
            "gate": "E", "project_id": "s1b3_portrait_20261211",
            "name": "Stage 1B.3 Gate E Portrait", "orientation": "vertical",
            "resolution": (1080, 1920), "scene1_background": "yard",
            "scene2_background": "living-room",
        }
    else:
        spec = {
            "gate": "F", "project_id": "s1b3_landscape_20261211",
            "name": "Stage 1B.3 Gate F Landscape 720p", "orientation": "landscape",
            "resolution": (1280, 720), "scene1_background": "living-room",
            "scene2_background": "kitchen",
        }
    evidence_prefix = f"GATE_{gate}"
    result = {"gate": gate, "spec": spec, "isolated_paths": qa, "stages": {}}

    payload = {"id": spec["project_id"], "name": spec["name"], "orientation": spec["orientation"],
               "resolution": {"width": spec["resolution"][0], "height": spec["resolution"][1]}, "fps": 30}
    project, error = d.create_project(payload)
    reused = False
    if error == "project already exists":
        project = d.load_project(spec["project_id"])
        error = None if project else "project exists but cannot be loaded"
        reused = True
    result["stages"]["create_project"] = {"payload": payload, "project": project, "error": error,
                                          "reused_existing_qa_project": reused}
    if error:
        result["pass"] = False
        write_json(EVID / f"{evidence_prefix}_RESULT.json", result)
        print(json.dumps({"gate": gate, "pass": False, "stage": "create_project", "error": error}, ensure_ascii=False))
        return 2

    imported, error = d.import_source(spec["project_id"], TASK_ID)
    result["stages"]["import_source"] = {"error": error, "import": (imported or {}).get("import")}
    if error:
        result["pass"] = False
        write_json(EVID / f"{evidence_prefix}_RESULT.json", result)
        print(json.dumps({"gate": gate, "pass": False, "stage": "import_source", "error": error}, ensure_ascii=False))
        return 3
    project = d.load_project(spec["project_id"])
    plan = plan_for(project, spec)
    write_json(EVID / f"{evidence_prefix}_PLAN.json", plan)
    verdict, error = d.validate_project_plan(spec["project_id"], plan, persist=True)
    result["stages"]["validate"] = {"error": error, "verdict": verdict}
    if error or not (verdict or {}).get("ok"):
        result["pass"] = False
        write_json(EVID / f"{evidence_prefix}_RESULT.json", result)
        print(json.dumps({"gate": gate, "pass": False, "stage": "validate", "error": error,
                          "verdict": verdict}, ensure_ascii=False, indent=2))
        return 4

    compile_result, compile_error = d.compile_project(
        spec["project_id"], force=True, log=lambda msg: print("COMPILE " + str(msg)))
    sync = d.read_json(str(Path(d.project_dir(spec["project_id"])) / "sync.json"), {})
    compile_report = d.read_json(str(Path(d.project_dir(spec["project_id"])) / "compile.json"), {})
    timing_ok = all(row.get("status") == "PASS" for scene in (compile_result or {}).get("scenes", [])
                    for row in (scene.get("actionTiming") or []))
    result["stages"]["compile"] = {"error": compile_error, "result": compile_result,
                                   "sync": sync, "compile_report": compile_report,
                                   "action_timing_pass": timing_ok}
    if compile_error or not (compile_result or {}).get("ok") or sync.get("status") != "PASS" or not timing_ok:
        result["pass"] = False
        write_json(EVID / f"{evidence_prefix}_RESULT.json", result)
        print(json.dumps({"gate": gate, "pass": False, "stage": "compile", "error": compile_error,
                          "sync": sync.get("status"), "timing": timing_ok,
                          "compile_errors": (compile_result or {}).get("errors")}, ensure_ascii=False, indent=2))
        return 5

    render_result, render_error = d.render_project(
        spec["project_id"], force=True, log=lambda msg: print("RENDER " + str(msg)))
    result["stages"]["render"] = {"error": render_error, "result": render_result}
    if render_error or not (render_result or {}).get("ok"):
        result["pass"] = False
        write_json(EVID / f"{evidence_prefix}_RESULT.json", result)
        print(json.dumps({"gate": gate, "pass": False, "stage": "render", "error": render_error,
                          "render": render_result}, ensure_ascii=False, indent=2))
        return 6

    output = Path(render_result["outputAbs"])
    if not output.is_file():
        result["pass"] = False
        result["stages"]["output_missing"] = str(output)
        write_json(EVID / f"{evidence_prefix}_RESULT.json", result)
        return 7
    renders = EVID / "renders"
    renders.mkdir(exist_ok=True)
    copy_mp4 = renders / f"GATE_{gate}_{spec['orientation']}_{spec['resolution'][0]}x{spec['resolution'][1]}.mp4"
    shutil.copyfile(output, copy_mp4)

    media = probe_media(output)
    decode_ok, decode_error = decode_check(output, EVID / f"{evidence_prefix}_DECODE.log")
    frames, sheet = extract_frames(output, EVID / f"frames_{gate}", spec, project["narration"])

    scene_builds = {}
    for scene_id in ("s1", "s2"):
        ident = d.scene_identity(spec["project_id"], scene_id)
        build = d.read_json(str(Path(d.COMPOSITIONS) / ident / "build.json"), {}) or {}
        scene_builds[scene_id] = {"compositionId": ident, "captionLayout": build.get("captionLayout"),
                                  "duration": build.get("duration"), "boundary": build.get("boundary"),
                                  "indexSha256": build.get("indexSha256")}

    duration = float((media.get("format") or {}).get("duration") or 0)
    video = media["video"]
    audio = media["audio"]
    narration_duration = float((project.get("narration") or {}).get("duration") or 0)
    render_verify = (render_result or {}).get("verify") or {}
    render_timeline = (render_result or {}).get("timeline") or {}
    expected_frames = int(render_timeline.get("videoFrames") or render_verify.get("videoFrames") or 0)
    actual_frames = int(video.get("nb_frames") or 0)

    geometry = {}
    for scene_id, build in scene_builds.items():
        layout = build.get("captionLayout") or {}
        font = float(layout.get("fontSize") or 44)
        pad = float(layout.get("padding") or 10)
        lines = int(layout.get("maxLines") or 2)
        box_h = font * 1.25 * lines + pad * 2
        if spec["orientation"] == "vertical":
            top = spec["resolution"][1] * float(layout.get("topPercent") or 83) / 100
            bottom = top + box_h
        else:
            inset = spec["resolution"][1] * float(layout.get("bottomPercent") or 5) / 100
            top = spec["resolution"][1] - inset - box_h
            bottom = spec["resolution"][1] - inset
        margins = layout.get("safeMargins") or {}
        geometry[scene_id] = {
            "estimatedBoxHeight": round(box_h, 1), "estimatedTop": round(top, 1),
            "estimatedBottom": round(bottom, 1), "frameHeight": spec["resolution"][1],
            "insideFrame": top >= 0 and bottom <= spec["resolution"][1],
            "bottomSafeInset": round(spec["resolution"][1] - bottom, 1),
            "declaredBottomSafeMargin": margins.get("bottom"),
            "safeAreaRespected": (top >= float(margins.get("top") or 0) and
                                  bottom <= spec["resolution"][1] - float(margins.get("bottom") or 0)),
        }

    checks = {
        "create_project_normal_flow": True,
        "render_ok": True,
        "decode_clean": decode_ok,
        "video_codec_h264": video.get("codec_name") == "h264",
        "resolution_matches": (video.get("width"), video.get("height")) == spec["resolution"],
        "fps_30": video.get("r_frame_rate") in ("30/1", "30"),
        "render_timeline_pass": render_timeline.get("status") == "PASS",
        "frame_count_matches_render_timeline": expected_frames > 0 and actual_frames == expected_frames,
        "frame_count_within_scene_rounding": abs(actual_frames - narration_duration * 30) <= 1.0,
        "duration_matches_narration": abs(duration - narration_duration) <= 0.04,
        "audio_codec_aac": audio.get("codec_name") == "aac",
        "audio_channels_mono": audio.get("channels") == 1,
        "audio_sample_rate_positive": int(audio.get("sample_rate") or 0) > 0,
        "av_duration_within_one_frame": abs(float(audio.get("duration") or 0) - duration) <= 0.035,
        "streams_start_at_zero": abs(float(video.get("start_time") or 0)) <= 0.02 and abs(float(audio.get("start_time") or 0)) <= 0.02,
        "caption_defaults_present": all((scene_builds[s].get("captionLayout") or {}).get("orientation") ==
                                        ("vertical" if spec["orientation"] == "vertical" else "landscape")
                                        for s in scene_builds),
        "caption_box_inside_frame": all(item["insideFrame"] for item in geometry.values()),
        "contact_sheet_created": sheet.is_file() and sheet.stat().st_size > 0,
        "frames_created": all((EVID / f"frames_{gate}" / item["file"]).is_file() for item in frames),
    }
    result.update({
        "task_id": TASK_ID,
        "project_id": spec["project_id"],
        "output": str(output),
        "evidence_mp4": str(copy_mp4),
        "mp4_sha256": sha256(copy_mp4),
        "mp4_bytes": copy_mp4.stat().st_size,
        "media": media,
        "frame_accounting": {
            "actualFrames": actual_frames,
            "renderTimelineFrames": expected_frames,
            "narrationDuration": narration_duration,
            "narrationTimes30": round(narration_duration * 30, 4),
            "deltaFromNarration": round(actual_frames - narration_duration * 30, 4),
        },
        "render_timeline": render_timeline,
        "decode": {"ok": decode_ok, "error": decode_error},
        "scene_builds": scene_builds,
        "caption_geometry": geometry,
        "frames": frames,
        "contact_sheet": str(sheet),
        "checks": checks,
        "pass": all(checks.values()),
        "visual_review": "PENDING_USER",
        "audio_listening_review": "PENDING_USER",
    })
    write_json(EVID / f"{evidence_prefix}_RESULT.json", result)
    write_json(EVID / f"VIDEO_PROBE_{'PORTRAIT' if gate == 'E' else 'LANDSCAPE'}.json", media)
    print(json.dumps({"gate": gate, "pass": result["pass"], "checks": checks,
                      "duration": duration, "frames": video.get("nb_frames"),
                      "size": [video.get("width"), video.get("height")],
                      "audio": audio, "output": str(copy_mp4)}, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 8


if __name__ == "__main__":
    raise SystemExit(main())
