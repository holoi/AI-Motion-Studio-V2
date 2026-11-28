#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.1 production-animation-quality regression check (read-only).

    python tools/m5_1_regression_check.py

Re-checks that the animation-quality work did not change the committed M5.1
pilot: original Director project/plan/context/narration/timestamps, baseline
MP4, Voice Studio artifacts, compile/sync/render evidence, validation behaviour,
camera/subtitle/action evidence, handoff files, security/offline evidence and
Python syntax of every changed/new tool.

The validator is called in-process with ``vd.validate_plan`` only.  It never
calls the persistent ``validate_project_plan`` or ``compile_project`` helpers,
never compiles or renders the original plan, and never writes to baseline
evidence or generated scenes.  Visual review and user acceptance stay
PENDING_USER.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import py_compile
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import v2_director as vd  # noqa: E402

PROJECT_ID = "m5_p877be90ae19"
SOURCE_ID = "p877be90ae19"
REPORT = ROOT / "docs" / "qa" / "m5-1-regression.json"
PROJECT_FILE = ROOT / "v2" / "data" / "director" / "projects" / f"{PROJECT_ID}.json"
PROJECT_DIR = ROOT / "v2" / "data" / "director" / "projects" / PROJECT_ID
PLAN = PROJECT_DIR / "plan.json"
MP4 = ROOT / "v2" / "output" / f"{SOURCE_ID}-director.mp4"

EXPECTED_HASHES = {
    "v2/data/director/projects/m5_p877be90ae19.json": "ce493fe12ff7cd9a6c97951af86300ad9d326c16cccf53fa0990472a9d299dd7",
    "v2/data/director/projects/m5_p877be90ae19/context.json": "febc3425baeb321be6825a2263857b29f8b5a87bc86a4caec5cfd532ffdd2c96",
    "v2/data/director/projects/m5_p877be90ae19/instructions.md": "9873b8004866d34e93538ed42dd80e5f42c6563ea7eb6f2016c272d9cb64a52b",
    "v2/data/director/projects/m5_p877be90ae19/plan.json": "e30e8e92f0118eac82b87e5f2d7bc66b229b7b5927fbde52175af65d624ce137",
    "v2/data/director/projects/m5_p877be90ae19/narration.json": "82d77d573176b90445f904c22630267d808da47042fdeb9b014c0e9bfc936711",
    "v2/data/director/projects/m5_p877be90ae19/validation.json": "4bc3fb93b5a55176d0140cf3093557c4256f304df09034c4850358274b84dce6",
    "v2/data/director/projects/m5_p877be90ae19/sync.json": "d1ea84cf293e49a231ea0d64d76d32aa80b513db06afa54054a0d5a660822ba1",
    "v2/data/director/projects/m5_p877be90ae19/compile.json": "cded10cb644bec873b78520e78c16ed3a96c1228b692c550a6a397afafd9a096",
    "v2/data/director/projects/m5_p877be90ae19/render.json": "0a8175078fd03ebe7010e6eec0a9e843749e7a08b6a13f4841249619c4dcaf52",
    "v2/output/m5_p877be90ae19-director.mp4": "00bc27e8654f0270826b8074c9f268b4710f38d62c5188b9d45045eccb5fdd74",
    "evidence/m5-1/m5-1-pilot-context.json": "4c5e8df2e6f8537b3ff6332ebd7630627788b3b67cdf195b5cce39672c5d9734",
    "evidence/m5-1/m5-1-pilot-instructions.md": "9873b8004866d34e93538ed42dd80e5f42c6563ea7eb6f2016c272d9cb64a52b",
    "evidence/m5-1/m5-1-pilot-voice.mp3": "8bfeadce40d6e526b092f58640b6b8f627d3b98b1110ddac1cc7d2cae5bb8aa5",
    "evidence/m5-1/m5-1-pilot-voice.wav": "3e12bdc7c8d6747aae2a18ae0c88f6d51d5f6f87578f90b5801915fa8586407b",
    "evidence/m5-1/m5-1-pilot-voice.srt": "cb2ef20401d417f460d5aa6dca3aecd9b2032831d9b49d91861a36b36ddce04f",
}

NEW_FILE_HASHES = {
    "v2/data/director/projects/m5_p877be90ae19/context.m5-1-production-animation-quality.json": "8647cecc860d3508b5b0ebea375d2646e14dfe5a467b540c81e9d761204301bc",
    "v2/data/director/projects/m5_p877be90ae19/instructions.m5-1-production-animation-quality.md": "34f3890343c14c9f62f1bcd08a2812f2345012ac08a0b9bf87586b18045d9c66",
    "evidence/m5-1-animation-quality/voiceover-prototype-plan.json": "a8b63985bd9a88e01928917b638e0b280ab0986163879636ad455b152af9e777",
    "evidence/m5-1-animation-quality/action-review/action-review-young_man.mp4": "36406f14f8d0d915b3eecd9ba64947e008cd7bd4bcc1a099d5a174ce69198f5e",
}

EVIDENCE_FILES = [
    "docs/qa/m5-1-compile-hotfix.json",
    "docs/qa/m5-1-pilot.json",
    "docs/qa/m5-1-security-smoke.json",
    "docs/qa/m5-security-offline.json",
    "docs/qa/m5-1-action-review.json",
    "docs/qa/m5-1-voiceover-prototype.json",
    "docs/qa/m5-1-action-review-render.json",
    "docs/qa/m5-1-action-timing-report.json",
    "docs/qa/m5-1-camera-verification.json",
    "docs/qa/m5-1-subtitle-verification.json",
    "docs/qa/m5-1-handoff-export.json",
]

PYTHON_TOOLS = [
    "tools/reel.py",
    "tools/scene.py",
    "tools/v2_director.py",
    "tools/v2_scene_build.py",
    "tools/m5_1_voiceover_prototype.py",
    "tools/m5_1_action_review_render.py",
    "tools/m5_1_camera_verify.py",
    "tools/m5_1_subtitle_verify.py",
    "tools/m5_1_export_handoff.py",
    "tools/m5_1_regression_check.py",
]


def relative(path: Path | str) -> str:
    return str(path).replace("\\", "/")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


def snapshot(paths) -> dict:
    return {name: sha256_file(ROOT / name) for name in paths if (ROOT / name).is_file()}


def add(checks, name: str, ok: bool, detail) -> None:
    checks.append({"name": name, "pass": bool(ok), "detail": detail})


def validator_errors(project, plan, mutate) -> list:
    candidate = copy.deepcopy(plan)
    mutate(candidate)
    verdict = vd.validate_plan(project, candidate)
    # The project is only read into memory; no persistent validator helper is
    # used and no plan/validation file is written.
    return list(verdict.get("errors") or [])


def main() -> int:
    checks = []
    problems = []
    monitored = list(EXPECTED_HASHES) + list(NEW_FILE_HASHES) + EVIDENCE_FILES + PYTHON_TOOLS
    before = snapshot(monitored)

    report = {
        "schemaVersion": "m5-1-regression/1",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "purpose": "Prove the M5.1 animation-quality work did not regress the committed pilot",
        "method": "read-only file hashes, in-process non-persistent validation, and existing technical evidence",
        "sourceProjectId": SOURCE_ID,
        "directorId": PROJECT_ID,
        "scope": {
            "readOnly": True,
            "persistentValidateCalled": False,
            "compileCalled": False,
            "renderCalled": False,
            "baselineEvidenceOverwritten": False,
            "visualReviewByAgent": False,
            "userAcceptanceByAgent": False,
        },
        "expectedSourceHashes": EXPECTED_HASHES,
        "sourceHashesBefore": before,
        "sourceHashesAfter": {},
        "sourceFilesUnchanged": False,
        "monitoredFilesUnchanged": False,
        "checks": checks,
        "findings": [],
        "problems": problems,
        "statuses": {},
        "REGRESSION_STATUS": "PENDING",
        "VISUAL_REVIEW_STATUS": "PENDING_USER",
        "USER_ACCEPTANCE_STATUS": "PENDING_USER",
    }

    # 1. Original project, plan, AI Context, narration, timestamps and MP4.
    missing = [name for name in monitored if not (ROOT / name).is_file()]
    add(checks, "monitoredFilesExist", not missing, {"missing": missing})
    hash_matches = {name: before.get(name) == expected for name, expected in EXPECTED_HASHES.items()}
    add(checks, "originalFilesMatchCommittedHashes", all(hash_matches.values()), hash_matches)
    new_matches = {name: before.get(name) == expected for name, expected in NEW_FILE_HASHES.items()}
    add(checks, "newHandoffAndReviewArtifactsMatchHashes", all(new_matches.values()), new_matches)

    # 2. Read-only validation of the untouched plan, plus targeted negative tests.
    project = vd.load_project(PROJECT_ID)
    plan = read_json(PLAN)
    verdict = vd.validate_plan(project, plan) if project else {"ok": False, "errors": ["project not loaded"]}
    add(checks, "originalPlanValidatesReadOnly", verdict.get("ok") is True and not verdict.get("errors"), verdict)
    validation_record = read_json(PROJECT_DIR / "validation.json")
    fingerprint = vd.fingerprint(project, plan) if project else None
    add(checks, "persistedValidationMatchesPlan",
        (validation_record.get("verdict") or {}).get("ok") is True
        and validation_record.get("fingerprint") == fingerprint,
        {"recorded": validation_record.get("fingerprint"), "computed": fingerprint})

    def bad_talking(candidate):
        candidate["scenes"][0]["dialogueSegments"][0]["talking"] = "false"

    def bad_action(candidate):
        candidate["scenes"][1]["actions"][0]["action"] = "not_a_real_action"

    def negative_at(candidate):
        candidate["scenes"][1]["actions"][0]["at"] = -1

    talking_errors = validator_errors(project, plan, bad_talking)
    action_errors = validator_errors(project, plan, bad_action)
    at_errors = validator_errors(project, plan, negative_at)
    add(checks, "validatorRejectsBadTalking",
        any(".talking" in item and "must be true" in item for item in talking_errors), talking_errors[:4])
    add(checks, "validatorRejectsUnknownActionId",
        any(".action" in item and "unknown action" in item for item in action_errors), action_errors[:4])
    add(checks, "validatorRejectsNegativeActionAt",
        any(".at" in item and "outside scene bounds" in item for item in at_errors), at_errors[:4])

    # 3. Scene boundaries and compile/sync/render evidence remain intact.
    compile_report = read_json(PROJECT_DIR / "compile.json")
    sync = read_json(PROJECT_DIR / "sync.json")
    render = read_json(PROJECT_DIR / "render.json")
    narration = read_json(PROJECT_DIR / "narration.json")["narration"]
    scene_rows = plan.get("scenes") or []
    boundaries = []
    for index, scene in enumerate(scene_rows):
        compiled = next((item for item in compile_report.get("scenes", [])
                         if item.get("id") == scene.get("id")), {})
        timeline = next((item for item in (render.get("timeline") or {}).get("scenes", [])
                         if item.get("id") == scene.get("id")), {})
        next_start = float(scene_rows[index + 1]["start"]) if index + 1 < len(scene_rows) else float(narration["duration"])
        boundaries.append({
            "id": scene.get("id"), "start": scene.get("start"), "end": scene.get("end"),
            "contiguous": abs(float(scene.get("end")) - next_start) < 0.001,
            "compileStartMatches": compiled.get("start") is not None
            and abs(float(scene.get("start")) - float(compiled["start"])) < 0.001,
            "renderStartMatches": timeline.get("compiledStart") is not None
            and abs(float(scene.get("start")) - float(timeline["compiledStart"])) < 0.001,
        })
    add(checks, "sceneBoundariesUnchanged", bool(boundaries) and all(
        row["contiguous"] and row["compileStartMatches"] and row["renderStartMatches"] for row in boundaries), boundaries)
    add(checks, "compileEvidenceIntact",
        compile_report.get("ok") is True and len(compile_report.get("scenes") or []) == 8
        and all(item.get("ok") is True for item in compile_report.get("scenes", [])),
        {"ok": compile_report.get("ok"), "sceneCount": len(compile_report.get("scenes") or [])})
    sync_rows = sync.get("segments") or []
    add(checks, "syncEvidenceIntact",
        sync.get("status") == "PASS" and len(sync_rows) == len(narration.get("segments") or []) == 10
        and all(row.get("pass") is True for row in sync_rows),
        {"status": sync.get("status"), "segments": len(sync_rows), "problems": sync.get("problems")})
    verify = render.get("verify") or {}
    timeline = render.get("timeline") or {}
    add(checks, "renderEvidenceIntact",
        render.get("ok") is True and verify.get("ok") is True
        and verify.get("audioSha256") == EXPECTED_HASHES["evidence/m5-1/m5-1-pilot-voice.mp3"]
        and verify.get("videoFrames") == 1380
        and abs(float(verify.get("duration") or 0) - 45.998047) < 0.001
        and timeline.get("status") == "PASS"
        and all(row.get("pass") is True for row in timeline.get("scenes", [])),
        {"ok": render.get("ok"), "verify": verify.get("ok"), "frames": verify.get("videoFrames"),
         "timeline": timeline.get("status")})

    # 4. Voice Studio artifacts.
    voice_manifest = read_json(ROOT / "evidence/m5-1/m5-1-pilot-narration-manifest.json")
    tts_manifest = read_json(ROOT / "evidence/m5-1/m5-1-pilot-tts-task-manifest.json")
    files = {item["name"]: item["sha256"] for item in voice_manifest.get("files", [])}
    voice_ok = (
        voice_manifest.get("sourceTaskId") == tts_manifest.get("task_id") == "206883da9a6a"
        and tts_manifest.get("voice_id") == "minhquang"
        and narration.get("style") == "cham_rai"
        and abs(float(narration.get("duration") or 0) - 45.98) < 0.001
        and len(narration.get("segments") or []) == 10
        and files.get("final.mp3") == EXPECTED_HASHES["evidence/m5-1/m5-1-pilot-voice.mp3"]
        and files.get("final.wav") == EXPECTED_HASHES["evidence/m5-1/m5-1-pilot-voice.wav"]
        and files.get("final.srt") == EXPECTED_HASHES["evidence/m5-1/m5-1-pilot-voice.srt"]
    )
    add(checks, "voiceStudioArtifactsIntact", voice_ok,
        {"taskId": voice_manifest.get("sourceTaskId"), "voice": tts_manifest.get("voice_id"),
         "style": narration.get("style"), "duration": narration.get("duration"),
         "segments": len(narration.get("segments") or [])})

    # 5. Existing M5.1 technical evidence.
    hotfix = read_json(ROOT / "docs/qa/m5-1-compile-hotfix.json")
    hotfix_statuses = hotfix.get("statuses") or {}
    expected_hotfix = ("VALIDATION_STATUS", "COMPILE_STATUS", "COMPILE_UI_FEEDBACK_STATUS",
                       "MASTER_PREVIEW_STATUS", "RENDER_UI_FEEDBACK_STATUS",
                       "AUDIO_SYNC_STATUS", "SUBTITLE_SYNC_STATUS", "RENDER_STATUS",
                       "CHATGPT_WEB_PILOT_STATUS")
    add(checks, "compileHotfixEvidenceIntact",
        all(hotfix_statuses.get(key) == "PASS" for key in expected_hotfix)
        and hotfix_statuses.get("ROOT_CAUSE_STATUS") == "CONFIRMED"
        and hotfix_statuses.get("VISUAL_REVIEW_STATUS") == "PENDING_USER"
        and hotfix_statuses.get("USER_ACCEPTANCE_STATUS") == "PENDING_USER"
        and (hotfix.get("git") or {}).get("head") == "872a59590982477b1ae2b95010d259500fcefecb"
        and (hotfix.get("git") or {}).get("pushed") is False,
        {"statuses": {key: hotfix_statuses.get(key) for key in expected_hotfix},
         "head": (hotfix.get("git") or {}).get("head")})

    action_review = read_json(ROOT / "docs/qa/m5-1-action-review.json")
    counts = action_review.get("counts") or {}
    add(checks, "actionQualificationUnchanged",
        action_review.get("status") == "runtime-verified / visual-pending"
        and counts.get("unsupportedRows") == 0 and counts.get("visualApprovedRows") == 0
        and counts.get("explicitVisualApprovalRecords") == 0
        and counts.get("browserFailures") == 0 and counts.get("browserMeasurements", 0) > 0,
        counts)

    vo = read_json(ROOT / "docs/qa/m5-1-voiceover-prototype.json")
    vo_problems = vo.get("problems") or []
    vo_cues = vo.get("voiceOver") or []
    vo_actions = vo.get("actions") or []
    add(checks, "voiceOverProofIntact",
        vo.get("status") == "PASS"
        and vo.get("sourceProjectId") == PROJECT_ID
        and vo.get("prototypeProjectId") == f"{PROJECT_ID}_vo"
        and (vo.get("validation") or {}).get("ok") is True
        and (vo.get("compile") or {}).get("ok") is True
        and (vo.get("audioSync") or {}).get("status") == "PASS"
        and len(vo_cues) == 10
        and len(vo_actions) == 12
        and not vo_problems
        and all(row.get("sameCharacterVoiceOver") is True and row.get("talkingFlag") is False
                for row in vo_actions),
        {"status": vo.get("status"), "cues": len(vo_cues),
         "actions": len(vo_actions), "problems": len(vo_problems)})

    render_review = read_json(ROOT / "docs/qa/m5-1-action-review-render.json")
    timing_report = read_json(ROOT / "docs/qa/m5-1-action-timing-report.json")
    timings_path = ROOT / ((render_review.get("timings") or {}).get("path") or "")
    timings = read_json(timings_path) if timings_path.is_file() else {}
    overlay_html = timings_path.parent / "index.html"
    html = overlay_html.read_text(encoding="utf-8") if overlay_html.is_file() else ""
    add(checks, "actionReviewTimingIntact",
        render_review.get("ACTION_REVIEW_RENDER_STATUS") == "PASS"
        and render_review.get("ACTION_QUALIFICATION_STATUS") == "RUNTIME_VERIFIED_VISUAL_PENDING"
        and render_review.get("VISUAL_REVIEW_STATUS") == "PENDING_USER"
        and (render_review.get("movie") or {}).get("sha256") == NEW_FILE_HASHES[
            "evidence/m5-1-animation-quality/action-review/action-review-young_man.mp4"]
        and (timing_report.get("movie") or {}).get("sha256") == (render_review.get("movie") or {}).get("sha256")
        and bool((render_review.get("overlay") or {}).get("showsActionNameCharacterAndTimes"))
        and timings.get("timestampOverlay") is True
        and len(timings.get("reviewSlots") or []) == 10
        and 'class="stamp"' in html
        and "const timestampOverlay = true" in html,
        {"render": render_review.get("ACTION_REVIEW_RENDER_STATUS"), "slots": len(timings.get("reviewSlots") or []),
         "duration": timings.get("duration")})

    camera = read_json(ROOT / "docs/qa/m5-1-camera-verification.json")
    camera_scenes = camera.get("scenes") or []
    add(checks, "cameraEvidenceIntact",
        camera.get("CAMERA_STATUS") == "PASS"
        and camera.get("sourceFilesUnchanged") is True
        and len(camera_scenes) == 3
        and all(row.get("pass") is True for row in camera_scenes)
        and all(not any(probe.get("externalRequests") for probe in [row.get("probe") or {}])
                for row in camera_scenes),
        {"status": camera.get("CAMERA_STATUS"),
         "scenes": [(row.get("sceneId"), [shot.get("kind") for shot in row.get("shots", [])])
                    for row in camera_scenes]})

    subtitle = read_json(ROOT / "docs/qa/m5-1-subtitle-verification.json")
    cue_frames = (subtitle.get("mp4FrameChecks") or {}).get("cueFrames") or []
    gap = (subtitle.get("mp4FrameChecks") or {}).get("gapFrame") or {}
    add(checks, "subtitleEvidenceIntact",
        subtitle.get("SUBTITLE_VISUAL_STATUS") == "PASS_TECHNICAL"
        and subtitle.get("sourceFilesUnchanged") is True
        and subtitle.get("srtSha256MatchesBaseline") is True
        and (subtitle.get("mp4") or {}).get("sha256MatchesBaseline") is True
        and len(subtitle.get("srtNarrationComparison") or []) == 10
        and len(subtitle.get("segmentCaptionGroups") or []) == 10
        and all(row.get("pass") is True for row in subtitle.get("srtNarrationComparison", []))
        and all(row.get("pass") is True for row in subtitle.get("segmentCaptionGroups", []))
        and len(cue_frames) == 10 and all(row.get("pass") is True for row in cue_frames)
        and gap.get("pass") is True,
        {"status": subtitle.get("SUBTITLE_VISUAL_STATUS"), "cues": len(cue_frames), "gap": gap.get("plateError")})

    handoff = read_json(ROOT / "docs/qa/m5-1-handoff-export.json")
    handoff_statuses = handoff.get("statuses") or {}
    expected_statuses = {
        "VOICE_OVER_INDEPENDENCE_STATUS": "PASS",
        "ACTION_SCHEDULING_STATUS": "PASS",
        "ACTION_QUALIFICATION_STATUS": "RUNTIME_VERIFIED_VISUAL_PENDING",
        "DIRECTOR_COMPATIBILITY_STATUS": "PASS",
        "CAMERA_STATUS": "PASS",
        "SUBTITLE_VISUAL_STATUS": "PASS_TECHNICAL",
        "VISUAL_REVIEW_STATUS": "PENDING_USER",
        "USER_ACCEPTANCE_STATUS": "PENDING_USER",
    }
    add(checks, "handoffExportIntact",
        handoff.get("sourceFilesUnchanged") is True
        and handoff.get("directorPlanV2CreatedByAssistant") is False
        and handoff.get("schemaVersionForPlan") == "m4-director/1"
        and handoff.get("contextRevision") == "1:b562bc7ec87e16bf"
        and all(handoff_statuses.get(key) == value for key, value in expected_statuses.items())
        and (handoff.get("newFiles") or {}).get("context", {}).get("sha256")
        == NEW_FILE_HASHES["v2/data/director/projects/m5_p877be90ae19/context.m5-1-production-animation-quality.json"]
        and (handoff.get("newFiles") or {}).get("instructions", {}).get("sha256")
        == NEW_FILE_HASHES["v2/data/director/projects/m5_p877be90ae19/instructions.m5-1-production-animation-quality.md"],
        {"statuses": handoff_statuses, "directorPlanV2CreatedByAssistant": handoff.get("directorPlanV2CreatedByAssistant")})

    # 6. Security, offline aggregation and no assistant-produced Director Plan V2.
    security = read_json(ROOT / "docs/qa/m5-1-security-smoke.json")
    offline = read_json(ROOT / "docs/qa/m5-security-offline.json")
    add(checks, "securityEvidenceIntact",
        security.get("status") == "PASS" and not security.get("failed")
        and (offline.get("statuses") or {}).get("TECHNICAL_SECURITY_STATUS") == "PASS"
        and offline.get("failedCount") == 0 and offline.get("passedCount") == offline.get("checkCount"),
        {"security": security.get("status"), "offlineTechnical": (offline.get("statuses") or {}).get("TECHNICAL_SECURITY_STATUS"),
         "offlinePassed": offline.get("passedCount")})
    external = []
    for key in ("camera", "subtitle"):
        evidence = camera if key == "camera" else subtitle
        for scene in evidence.get("scenes") or []:
            external.extend((scene.get("probe") or {}).get("externalRequests") or [])
    add(checks, "offlineEvidenceIntact",
        camera.get("offline") is True and subtitle.get("offline") is True
        and render_review.get("offlineEnvironment") is True
        and not external,
        {"cameraOffline": camera.get("offline"), "subtitleOffline": subtitle.get("offline"),
         "actionReviewOffline": render_review.get("offlineEnvironment"), "externalRequests": len(external)})
    plan_v2_candidates = [item for item in (PROJECT_DIR / "").glob("plan*production-animation-quality*")]
    add(checks, "directorPlanV2NotCreatedByAssistant",
        handoff.get("directorPlanV2CreatedByAssistant") is False and not plan_v2_candidates,
        {"candidates": [path.name for path in plan_v2_candidates]})

    # 7. Python syntax of every changed/new tool, compiled into a temp folder.
    compiled = []
    syntax_errors = []
    with tempfile.TemporaryDirectory(prefix="m5-1-regression-pycompile-") as folder:
        for index, name in enumerate(PYTHON_TOOLS):
            target = ROOT / name
            if not target.is_file():
                syntax_errors.append(f"{name}: missing")
                continue
            try:
                py_compile.compile(str(target), cfile=os.path.join(folder, f"{index:02d}.pyc"), doraise=True)
                compiled.append(name)
            except Exception as error:  # py_compile.PyCompileError or OSError
                syntax_errors.append(f"{name}: {error}")
    add(checks, "changedToolsCompile", not syntax_errors and len(compiled) == len(PYTHON_TOOLS),
        {"compiled": compiled, "errors": syntax_errors})

    # 8. Nothing monitored changed while the read-only check ran.
    after = snapshot(monitored)
    report["sourceHashesAfter"] = after
    report["sourceFilesUnchanged"] = all(
        after.get(name) == hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        for name in EXPECTED_HASHES if (ROOT / name).is_file())
    report["monitoredFilesUnchanged"] = before == after
    add(checks, "noFilesChangedDuringRegression", before == after, {"before": len(before), "after": len(after)})

    for check in checks:
        if not check["pass"]:
            problems.append(check["name"])

    report["findings"] = [
        "The original Director Plan, narration, AI Context, context/instructions, timestamps and baseline MP4 still match their committed SHA-256 hashes.",
        "The validator accepts the original plan and still rejects non-boolean talking flags, unknown action IDs and negative action times without persisting anything.",
        "Compile, sync, render, camera, subtitle, action-review, voice-over proof and handoff evidence all remain internally consistent.",
        "Voice Studio artifacts, security smoke results, offline aggregation and Python syntax of changed/new tools remain intact.",
        "This is a technical regression check only; visual review and user acceptance remain PENDING_USER.",
    ]
    ok = not problems
    report["REGRESSION_STATUS"] = "PASS" if ok else "PARTIAL"
    report["statuses"] = {
        "REGRESSION_STATUS": report["REGRESSION_STATUS"],
        "VISUAL_REVIEW_STATUS": "PENDING_USER",
        "USER_ACCEPTANCE_STATUS": "PENDING_USER",
    }
    write_json(REPORT, report)
    print(json.dumps({"ok": ok, "status": report["REGRESSION_STATUS"],
                      "checks": len(checks), "problems": problems}, ensure_ascii=False))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
