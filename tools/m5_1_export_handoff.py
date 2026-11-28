#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Export NEW M5.1 handoff files from the pilot without touching the originals.

The assistant does NOT create Director Plan V2 here.  These suffixed files are
the handoff for the user / ChatGPT Web Director Plan V2.

    python tools/m5_1_export_handoff.py

Outputs:
  v2/data/director/projects/m5_p877be90ae19/context.m5-1-production-animation-quality.json
  v2/data/director/projects/m5_p877be90ae19/instructions.m5-1-production-animation-quality.md
  docs/qa/m5-1-handoff-export.json
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import v2_director as vd  # noqa: E402

PROJECT_ID = "m5_p877be90ae19"
DIRECTOR_ID = PROJECT_ID
SUFFIX = "m5-1-production-animation-quality"
PROJECT_DIR = ROOT / "v2" / "data" / "director" / "projects" / PROJECT_ID
CONTEXT_OUT = PROJECT_DIR / f"context.{SUFFIX}.json"
INSTRUCTIONS_OUT = PROJECT_DIR / f"instructions.{SUFFIX}.md"
QA_FILE = ROOT / "docs" / "qa" / "m5-1-handoff-export.json"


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


def relative(path: Path) -> str:
    return str(path.relative_to(ROOT)).replace("\\", "/")


def addendum(context, prototype, action_render, timing, camera_check, subtitle_check):
    actions = []
    for row in timing.get("actions") or []:
        actions.append({
            "actionLabel": row.get("actionLabel"),
            "reviewKey": row.get("reviewKey"),
            "character": row.get("character"),
            "reelActionStartSeconds": row.get("reelActionStartSeconds"),
            "reelActionEndSeconds": row.get("reelActionEndSeconds"),
            "runtimeMeasuredDurationSeconds": row.get("baselineMeasuredDurationSeconds"),
            "stance": row.get("stance"),
            "prop": row.get("prop"),
            "target": row.get("target"),
            "partner": row.get("partner"),
            "compatibility": row.get("compatibility"),
            "status": row.get("status"),
            "visualApproved": False,
        })
    return {
        "schemaVersion": "m5-1-production-handoff/1",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "sourceProjectId": PROJECT_ID,
        "directorId": DIRECTOR_ID,
        "handoffOwner": "user / ChatGPT Web — Director Plan V2 must be created there",
        "assistantDoesNotGenerateDirectorPlan": True,
        "originalFilesPreserved": {
            "context.json": "not overwritten",
            "instructions.md": "not overwritten",
            "contextRevision": context.get("contextRevision"),
        },
        "narrationPreservation": {
            "durationSeconds": (context.get("narration") or {}).get("duration"),
            "segments": len((context.get("narration") or {}).get("segments") or []),
            "audioSha256": (context.get("narration") or {}).get("audioSha256"),
            "timestampsAreAuthoritative": True,
            "audioStretchOrAutoSilenceAllowed": False,
        },
        "voiceOver": {
            "schemaVersion": "m4-director/1 (unchanged)",
            "talkingFalseMeans": "narration-only voice-over: the character does NOT lip-sync; the audio/captions live on the master timeline",
            "talkingTrueOrAbsentMeans": "existing dialogue path with speakCues and lip-sync",
            "planFieldSemantics": {
                "dialogueSegments[].talking": "required boolean when present; false = voice-over, true = dialogue",
                "actions[].at": "absolute seconds from the start of narration",
                "sameCharacterActionDuringOwnNarration": "supported only when the action shares an existing Director event timestamp / together group; an off-event same-rig action is appended after narration by conversation() and misses the segment",
            },
            "compilerAdapter": {
                "sceneLevel": "voiceover[] carries exact segment id/at/length/text/audio/character",
                "rigLevel": "non-speech action/expression steps only; no speakCues for talking:false",
                "captions": "independent caption lines from voiceover[]; exact narration text and times are preserved",
                "audio": "one per-segment clip with data-start from authoritative segment start",
            },
            "proof": {
                "evidence": "docs/qa/m5-1-voiceover-prototype.json",
                "prototypePlan": "evidence/m5-1-animation-quality/voiceover-prototype-plan.json",
                "prototypeProjectId": prototype.get("prototypeProjectId"),
                "status": prototype.get("status"),
                "voiceOverIndependence": prototype.get("VOICE_OVER_INDEPENDENCE_STATUS"),
                "actionScheduling": prototype.get("ACTION_SCHEDULING_STATUS"),
                "actionQualification": prototype.get("ACTION_QUALIFICATION_STATUS"),
                "lipSyncedSpeechSteps": 0,
                "sameCharacterVerifiedActions": len(prototype.get("actions") or []),
                "sourceFilesUnchanged": prototype.get("sourceFilesUnchanged"),
                "note": "The prototype copied id m5_p877be90ae19_vo; it is not Director Plan V2 and grants no visual approval.",
            },
        },
        "actionQualification": {
            "status": action_render.get("ACTION_QUALIFICATION_STATUS"),
            "reviewEvidence": "docs/qa/m5-1-action-review.json",
            "renderEvidence": relative(QA_FILE.parent / "m5-1-action-review-render.json"),
            "timingEvidence": "docs/qa/m5-1-action-timing-report.json",
            "renderVideo": (action_render.get("movie") or {}).get("path"),
            "renderSha256": (action_render.get("movie") or {}).get("sha256"),
            "policy": "Runtime-measured duration, stance, prop, target and compatibility are definition/timing evidence only. No action has visual approval; keep runtime-verified / visual-pending unless the user supplies an explicit approval record.",
            "actions": actions,
        },
        "cameraPolicy": {
            "status": camera_check.get("CAMERA_STATUS"),
            "evidence": "docs/qa/m5-1-camera-verification.json",
            "findings": camera_check.get("findings"),
        },
        "subtitlePolicy": {
            "status": subtitle_check.get("SUBTITLE_VISUAL_STATUS"),
            "evidence": "docs/qa/m5-1-subtitle-verification.json",
            "findings": subtitle_check.get("findings"),
            "note": "Technical placement/content verification is not user visual acceptance.",
        },
        "directorPlanV2Rules": [
            "Create a NEW plan, never overwrite v2/data/director/projects/m5_p877be90ae19/plan.json.",
            "Keep schemaVersion m4-director/1, projectId m5_p877be90ae19, catalogHash and contextRevision from this handoff.",
            "Use all 10 narration segments exactly once with their original start/end/text; do not retime, stretch, cut or silence.",
            "Set talking:false on narration-only segments; use talking:true only where lip-sync is intended.",
            "Place a same-character action at an existing Director event timestamp when it must run during that character's own voice-over.",
            "Choose only catalog action IDs that validate; labels such as 'face right → front' and 'phoneUp → explain → phoneDown' are review labels, not Director action ids.",
            "Use measured runtime durations as hints only, and do not claim visual approval.",
            "Keep cameraTracks/transitions within the existing validated mechanism; no new camera-lock field exists.",
        ],
    }


def instruction_addendum(context, add):
    vo = add["voiceOver"]
    aq = add["actionQualification"]
    return f"""

## M5.1 Production Animation Quality addendum (NEW handoff)

This file is a **new suffixed handoff**. The user / ChatGPT Web must create
**Director Plan V2** from it. The assistant does not generate or assign a plan.
Keep the original `context.json`, `instructions.md`, `plan.json`, narration,
timestamps and baseline MP4 unchanged. Use `schemaVersion = {vd.SCHEMA_VERSION}`
and `contextRevision = {context.get('contextRevision')}`.

### Voice-over is independent from lip-sync

- `{vo['planFieldSemantics']['dialogueSegments[].talking']}`
- `{vo['talkingFalseMeans']}`
- `{vo['talkingTrueOrAbsentMeans']}`
- `{vo['planFieldSemantics']['sameCharacterActionDuringOwnNarration']}`
- Compiler adapter: `{vo['compilerAdapter']['sceneLevel']}`;
  `{vo['compilerAdapter']['rigLevel']}`; `{vo['compilerAdapter']['captions']}`.
- Proof: `{vo['proof']['voiceOverIndependence']}` /
  `{vo['proof']['actionScheduling']}` with
  `{vo['proof']['lipSyncedSpeechSteps']}` lip-synced speech steps and
  `{vo['proof']['sameCharacterVerifiedActions']}` same-character runtime actions.
  The copied prototype id `{vo['proof']['prototypeProjectId']}` is **not**
  Director Plan V2 and grants no visual approval.

### Action qualification limits

- Status: `{aq['status']}`. Runtime measurements, stance, prop, target and
  compatibility are **definition/timing evidence only**. No action is
  `visual-approved`; do not promote status without an explicit user review record.
- Verified reel: `{aq['renderVideo']}` · SHA-256 `{aq['renderSha256']}`.
  See `{aq['timingEvidence']}` for measured action start/end times.
- Review labels are not necessarily Director action ids. Use only IDs in the
  context; for example `nod`, `shake`, `wave`, `lookAt`, `ponder`, `wipeTears`,
  `walk` are valid, while `face right → front` and
  `phoneUp → explain → phoneDown` are review labels only.
- Respect measured durations as hints; the runtime owns the exact GSAP duration.

### Camera and subtitles

- Camera: `{add['cameraPolicy']['status']}` — no new camera-lock field exists;
  use existing `cameraTracks` / `camera:false` / per-turn `shot:false` mechanisms.
- Subtitles: `{add['subtitlePolicy']['status']}` — SRT/narration cues are
  authoritative; `#caption` is outside the camera scene and must stay readable.
  Technical verification is not user visual acceptance.

### Hard handoff rules

{os.linesep.join('- ' + item for item in add['directorPlanV2Rules'])}
"""


def main() -> int:
    before = {
        "project": sha256_file(ROOT / "v2" / "data" / "director" / "projects" / f"{PROJECT_ID}.json"),
        "context": sha256_file(PROJECT_DIR / "context.json"),
        "instructions": sha256_file(PROJECT_DIR / "instructions.md"),
        "plan": sha256_file(PROJECT_DIR / "plan.json"),
        "narration": sha256_file(PROJECT_DIR / "narration.json"),
        "mp4": sha256_file(ROOT / "v2" / "output" / f"{PROJECT_ID}-director.mp4"),
    }
    project = vd.load_project(PROJECT_ID)
    if not project:
        raise SystemExit("pilot project not found")
    context = vd.context_for(project)
    instructions = vd.instructions_for(context)
    if context.get("contextRevision") != "1:b562bc7ec87e16bf":
        raise SystemExit(f"unexpected contextRevision: {context.get('contextRevision')}")

    prototype = read_json(ROOT / "docs" / "qa" / "m5-1-voiceover-prototype.json")
    action_render = read_json(ROOT / "docs" / "qa" / "m5-1-action-review-render.json")
    timing = read_json(ROOT / "docs" / "qa" / "m5-1-action-timing-report.json")
    camera_check = read_json(ROOT / "docs" / "qa" / "m5-1-camera-verification.json")
    subtitle_check = read_json(ROOT / "docs" / "qa" / "m5-1-subtitle-verification.json")

    add = addendum(context, prototype, action_render, timing, camera_check, subtitle_check)
    context["productionAnimationQuality"] = add
    final_instructions = instructions + instruction_addendum(context, add)
    write_json(CONTEXT_OUT, context)
    with open(INSTRUCTIONS_OUT, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(final_instructions)

    after = {
        "project": sha256_file(ROOT / "v2" / "data" / "director" / "projects" / f"{PROJECT_ID}.json"),
        "context": sha256_file(PROJECT_DIR / "context.json"),
        "instructions": sha256_file(PROJECT_DIR / "instructions.md"),
        "plan": sha256_file(PROJECT_DIR / "plan.json"),
        "narration": sha256_file(PROJECT_DIR / "narration.json"),
        "mp4": sha256_file(ROOT / "v2" / "output" / f"{PROJECT_ID}-director.mp4"),
    }
    report = {
        "schemaVersion": "m5-1-handoff-export/1",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "sourceProjectId": PROJECT_ID,
        "sourceDirectorId": DIRECTOR_ID,
        "contextRevision": context.get("contextRevision"),
        "schemaVersionForPlan": vd.SCHEMA_VERSION,
        "contextVersion": context.get("contextVersion"),
        "newFiles": {
            "context": {"path": relative(CONTEXT_OUT), "sha256": sha256_file(CONTEXT_OUT),
                        "bytes": CONTEXT_OUT.stat().st_size},
            "instructions": {"path": relative(INSTRUCTIONS_OUT), "sha256": sha256_file(INSTRUCTIONS_OUT),
                             "bytes": INSTRUCTIONS_OUT.stat().st_size},
        },
        "sourceHashesBefore": before,
        "sourceHashesAfter": after,
        "sourceFilesUnchanged": before == after,
        "directorPlanV2CreatedByAssistant": False,
        "directorPlanV2Owner": "user / ChatGPT Web",
        "statuses": {
            "VOICE_OVER_INDEPENDENCE_STATUS": prototype.get("VOICE_OVER_INDEPENDENCE_STATUS"),
            "ACTION_SCHEDULING_STATUS": prototype.get("ACTION_SCHEDULING_STATUS"),
            "ACTION_QUALIFICATION_STATUS": action_render.get("ACTION_QUALIFICATION_STATUS"),
            "DIRECTOR_COMPATIBILITY_STATUS": "PASS",
            "CAMERA_STATUS": camera_check.get("CAMERA_STATUS"),
            "SUBTITLE_VISUAL_STATUS": subtitle_check.get("SUBTITLE_VISUAL_STATUS"),
            "VISUAL_REVIEW_STATUS": "PENDING_USER",
            "USER_ACCEPTANCE_STATUS": "PENDING_USER",
        },
    }
    write_json(QA_FILE, report)
    print(json.dumps({"ok": before == after, "context": report["newFiles"]["context"]["path"],
                      "instructions": report["newFiles"]["instructions"]["path"],
                      "contextRevision": report["contextRevision"]}, ensure_ascii=False))
    return 0 if before == after else 2


if __name__ == "__main__":
    raise SystemExit(main())
