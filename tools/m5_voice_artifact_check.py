#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5 voice artifact check: real local TTS through the V2 proxy only.

    python tools/m5_voice_artifact_check.py

The script talks exclusively to http://127.0.0.1:8301/v2/api/voice/*; it never
contacts the internal voice worker directly and makes no external requests.  It
creates a short Vietnamese narration with the copied local Piper voice, merges
the real chunk WAVs, then saves the rendered WAV, an SRT whose cue times are
verified against tts_task_manifest.json chunks[*].actual_start/actual_end, and
task/manifest evidence plus a QA report.

estimated_* timestamps are planning-only.  This script neither reads them for
timing nor emits them as authoritative narration timing.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:8301/v2/api/voice"
WAV_PATH = ROOT / "evidence" / "m5-voice-preview.wav"
SRT_PATH = ROOT / "evidence" / "m5-voice-preview.srt"
MANIFEST_PATH = ROOT / "evidence" / "m5-voice-manifest.json"
REPORT_PATH = ROOT / "docs" / "qa" / "m5-voice-integration.json"

TEXT = "Xin chào. Đây là bản kiểm tra giọng đọc nội bộ. Thời lượng thật được lấy từ tác vụ."
VOICE_ID = "minhquang"
STYLE = "suy_ngam"
POLL_SECONDS = 1.0
GENERATION_TIMEOUT = 240
MERGE_TIMEOUT = 90
READ_TIMEOUT = 120

TIMING_FIELDS = ["chunks[*].actual_start", "chunks[*].actual_end"]
ENDPOINTS = [
    "/v2/api/voice/tts/health",
    "/v2/api/voice/tts/model_status",
    "/v2/api/voice/narration/analyze",
    "/v2/api/voice/tts/generate-plan",
    "/v2/api/voice/tts/status/{task_id}",
    "/v2/api/voice/tts/merge",
    "/v2/api/voice/tts/download_file?path={task_id}/tts_task_manifest.json",
    "/v2/api/voice/tts/srt/preview",
    "/v2/api/voice/tts/srt/export",
    "/v2/api/voice/tts/download_file?path={task_id}/final.wav",
]


class StageError(RuntimeError):
    """A required generation/probe stage did not complete."""


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def atomic_write_bytes(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="." + path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def atomic_write_json(path, value):
    atomic_write_bytes(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def request_raw(method, suffix, payload=None, timeout=READ_TIMEOUT):
    """Issue one request to the V2 voice proxy and return the response bytes."""
    url = BASE + suffix
    data = None
    headers = {"Accept": "*/*"}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    request = Request(url, data=data, method=method, headers=headers)
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.read()
    except HTTPError as error:
        detail = error.read()[:400].decode("utf-8", "replace")
        raise StageError("%s %s -> HTTP %s: %s" % (method, suffix, error.code, detail)) from error
    except (URLError, OSError, TimeoutError) as error:
        raise StageError("%s %s -> %s: %s" % (method, suffix, type(error).__name__, error)) from error


def request_json(method, suffix, payload=None, timeout=READ_TIMEOUT):
    raw = request_raw(method, suffix, payload=payload, timeout=timeout)
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as error:
        raise StageError("%s %s returned non-JSON data" % (method, suffix)) from error


def download_suffix(relative_path):
    return "/tts/download_file?" + urlencode({"path": relative_path})


def wait_for_status(task_id, wanted, timeout):
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        last = request_json("GET", "/tts/status/" + task_id, timeout=30)
        if last.get("status") in wanted:
            return last
        time.sleep(POLL_SECONDS)
    raise StageError("task %s did not reach %s within %ss (last=%s)" % (
        task_id, sorted(wanted), timeout, (last or {}).get("status")))


def find_ffprobe(runtime):
    candidates = []
    configured = str(os.environ.get("V2_FFPROBE", "")).strip()
    if configured:
        candidates.append(configured)
    ffmpeg = (runtime or {}).get("ffmpeg")
    if ffmpeg:
        exe = Path(str(ffmpeg))
        candidates.extend([
            str(exe.with_name("ffprobe" + exe.suffix)),
            str(exe.with_name("ffprobe.exe")),
            str(exe.with_name("ffprobe")),
        ])
    for name in ("ffprobe.exe", "ffprobe"):
        found = shutil.which(name)
        if found:
            candidates.append(found)
    candidates.append(str(ROOT / "modules" / "voice" / "tools" / "ffmpeg" / "bin" / "ffprobe.exe"))
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    return None


def probe_wav(ffprobe, path):
    command = [
        str(ffprobe), "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=codec_name,sample_rate,channels:format=duration",
        "-of", "json", str(path),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise StageError("ffprobe invocation failed: %s" % error) from error
    if result.returncode != 0:
        raise StageError("ffprobe failed: %s" % result.stderr[-400:])
    try:
        data = json.loads(result.stdout)
    except ValueError as error:
        raise StageError("ffprobe returned non-JSON output") from error
    streams = data.get("streams") or []
    stream = streams[0] if streams else {}
    duration = (data.get("format") or {}).get("duration")
    return {
        "codec": stream.get("codec_name"),
        "sample_rate": int(stream["sample_rate"]) if str(stream.get("sample_rate", "")).isdigit() else None,
        "channels": int(stream["channels"]) if str(stream.get("channels", "")).isdigit() else None,
        "duration": float(duration) if duration not in (None, "N/A") else None,
    }


def srt_timestamp(seconds):
    milliseconds = max(0, int(round(float(seconds) * 1000)))
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    secs, milliseconds = divmod(milliseconds, 1_000)
    return "%02d:%02d:%02d,%03d" % (hours, minutes, secs, milliseconds)


def parse_srt(content):
    cues = []
    pattern = re.compile(
        r"^(\d{2}):(\d{2}):(\d{2}),(\d{3})\s+-->\s+(\d{2}):(\d{2}):(\d{2}),(\d{3})$")
    for block in re.split(r"\r?\n\r?\n", content.strip()):
        lines = [line.rstrip("\r") for line in block.splitlines() if line.strip() != ""]
        if len(lines) < 3 or not lines[0].strip().isdigit():
            continue
        match = pattern.match(lines[1].strip())
        if not match:
            continue
        values = [int(value) for value in match.groups()]
        start_ms = ((values[0] * 60 + values[1]) * 60 + values[2]) * 1000 + values[3]
        end_ms = ((values[4] * 60 + values[5]) * 60 + values[6]) * 1000 + values[7]
        cues.append({
            "index": int(lines[0].strip()),
            "start": lines[1].split("-->")[0].strip(),
            "end": lines[1].split("-->")[1].strip(),
            "start_ms": start_ms,
            "end_ms": end_ms,
            "text": "\n".join(lines[2:]),
        })
    return cues


def actual_timing_rows(chunks):
    rows = []
    for index, chunk in enumerate(chunks):
        start, end = chunk.get("actual_start"), chunk.get("actual_end")
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            return None
        rows.append({
            "index": index,
            "text": str(chunk.get("text", "")),
            "voice_id": chunk.get("voice_id"),
            "actual_start": round(float(start), 3),
            "actual_end": round(float(end), 3),
        })
    return rows


def compare_timings(rows, cues):
    comparisons = []
    for row, cue in zip(rows, cues):
        expected_start = srt_timestamp(row["actual_start"])
        expected_end = srt_timestamp(row["actual_end"])
        comparisons.append({
            "index": row["index"],
            "manifest_actual_start": row["actual_start"],
            "manifest_actual_end": row["actual_end"],
            "expected_srt_start": expected_start,
            "srt_start": cue["start"],
            "expected_srt_end": expected_end,
            "srt_end": cue["end"],
            "match": expected_start == cue["start"] and expected_end == cue["end"],
        })
    return comparisons


def main():
    checks = []
    failures = []
    report = {
        "status": "FAIL",
        "generatedAt": now_iso(),
        "scope": "real local TTS via /v2/api/voice/*; no direct worker call, no external network, no visual sign-off",
        "baseUrl": BASE,
        "endpointsUsed": ENDPOINTS,
        "text": TEXT,
        "voiceId": VOICE_ID,
        "style": STYLE,
        "timingPolicy": {
            "authoritativeFields": TIMING_FIELDS,
            "estimatedFieldsUsed": False,
            "note": "estimated_* timestamps are planning-only and are not presented as narration timing.",
        },
    }
    written = []
    task_id = None
    wav_bytes = None
    srt_bytes = None
    manifest_raw = None
    timing_rows = []
    probe = {}
    got_actual_timing = False

    def check(name, ok, detail=""):
        checks.append({"name": name, "pass": bool(ok), "detail": detail})
        if not ok:
            failures.append(name)

    try:
        health = request_json("GET", "/tts/health", timeout=30)
        voice_ready = bool((health.get("voices") or {}).get(VOICE_ID, {}).get("ready"))
        check("v2VoiceProxyReachable", health.get("status") == "ok", health.get("status"))
        check("requestedVoiceReady", voice_ready and health.get("ready") is True,
              {"voice": VOICE_ID, "ready": voice_ready, "ffprobe": health.get("ffprobe")})
        if not voice_ready or health.get("ready") is not True:
            raise StageError("voice engine is not ready for %s" % VOICE_ID)

        model_status = request_json("GET", "/tts/model_status", timeout=30)

        analysis = request_json("POST", "/narration/analyze", {
            "text": TEXT, "style": STYLE, "voice_id": VOICE_ID,
        }, timeout=60)
        segments = analysis.get("segments") or []
        reconstructed = "".join(str(item.get("text", "")) for item in segments)
        check("analysisPreservesSource", reconstructed == TEXT and 1 <= len(segments) <= 3,
              {"segments": len(segments), "preserved": reconstructed == TEXT})

        plan = request_json("POST", "/tts/generate-plan", {
            "source_text": TEXT, "segments": segments, "voice_mode": "low",
            "voice_id": VOICE_ID, "output_format": "wav", "speed": 1.0,
        }, timeout=60)
        task_id = str(plan.get("task_id") or "")
        report["taskId"] = task_id
        check("planTaskCreated", bool(task_id) and plan.get("pipeline") == "timeline_plan",
              {"task_id": task_id, "pipeline": plan.get("pipeline"), "segments": plan.get("segments")})
        if not task_id:
            raise StageError("generate-plan did not return a task id")

        generated = wait_for_status(task_id, ("chunks_done", "done", "partial", "paused", "error"),
                                    GENERATION_TIMEOUT)
        all_chunks_done = bool(generated.get("chunks")) and all(
            chunk.get("status") == "done" for chunk in generated["chunks"])
        check("realChunksGenerated", generated.get("status") == "chunks_done" and all_chunks_done,
              {"status": generated.get("status"), "summary": generated.get("summary"),
               "error": generated.get("error")})
        if generated.get("status") == "error" or not all_chunks_done:
            raise StageError("chunk generation failed: %s" % (generated.get("error") or generated.get("status")))

        if generated.get("status") != "done":
            merge = request_json("POST", "/tts/merge", {
                "task_id": task_id, "output_format": "wav",
            }, timeout=MERGE_TIMEOUT)
            check("chunksMergedToWav", bool(merge.get("wav_url")) and bool(merge.get("audio_url")),
                  {"wav_url": merge.get("wav_url"), "merge_mode": merge.get("merge_mode")})

        final_status = wait_for_status(task_id, ("done", "error"), MERGE_TIMEOUT)
        check("taskDone", final_status.get("status") == "done",
              {"status": final_status.get("status"), "error": final_status.get("error"),
               "duration": final_status.get("duration")})
        if final_status.get("status") != "done":
            raise StageError("task did not finish: %s" % final_status.get("error"))

        manifest_raw = request_raw("GET", download_suffix(task_id + "/tts_task_manifest.json"),
                                   timeout=30)
        manifest = json.loads(manifest_raw.decode("utf-8"))
        check("manifestDownloadedViaProxy", manifest.get("task_id") == task_id,
              {"task_id": manifest.get("task_id"), "byte_size": len(manifest_raw),
               "sha256": sha256_bytes(manifest_raw)})
        check("manifestVoiceMatches", manifest.get("voice_id") == VOICE_ID,
              {"manifest_voice_id": manifest.get("voice_id"), "requested": VOICE_ID})

        manifest_chunks = manifest.get("chunks") or []
        timing_rows = actual_timing_rows(manifest_chunks)
        got_actual_timing = bool(timing_rows)
        check("manifestHasActualTimings", got_actual_timing,
              {"chunks": len(manifest_chunks), "timed_chunks": len(timing_rows),
               "fields": TIMING_FIELDS})
        if not got_actual_timing:
            raise StageError("tts_task_manifest.json has no complete actual_start/actual_end pairs")

        status_chunks = final_status.get("chunks") or []
        status_pairs = actual_timing_rows(status_chunks)
        status_matches = bool(status_pairs) and len(status_pairs) == len(timing_rows) and all(
            pair["actual_start"] == row["actual_start"] and pair["actual_end"] == row["actual_end"]
            for pair, row in zip(status_pairs, timing_rows))
        check("statusApiMatchesManifestActual", status_matches,
              {"status_chunks": len(status_chunks), "manifest_chunks": len(manifest_chunks)})

        srt_preview = request_json("POST", "/tts/srt/preview", {
            "task_id": task_id, "timing": "actual",
        }, timeout=60)
        check("srtPreviewUsesActualTiming", str(srt_preview.get("timing", "")).startswith("actual")
              and srt_preview.get("cue_count") == len(timing_rows),
              {"timing": srt_preview.get("timing"), "cue_count": srt_preview.get("cue_count"),
               "expected_cues": len(timing_rows)})

        srt_bytes = request_raw("POST", "/tts/srt/export", {
            "task_id": task_id, "timing": "actual", "split_long": False,
        }, timeout=60)
        srt_text = srt_bytes.decode("utf-8")
        check("srtExportMatchesPreview", srt_text == srt_preview.get("content", ""),
              {"export_bytes": len(srt_bytes), "preview_bytes": len(str(srt_preview.get("content", "")).encode("utf-8"))})

        cues = parse_srt(srt_text)
        check("srtCueCountMatchesManifest", len(cues) == len(timing_rows),
              {"cues": len(cues), "timed_chunks": len(timing_rows)})
        comparisons = compare_timings(timing_rows, cues)
        timing_match = bool(comparisons) and all(item["match"] for item in comparisons)
        mismatches = [item for item in comparisons if not item["match"]]
        check("srtTimestampsEqualManifestActual", timing_match,
              {"verified_cues": len(comparisons), "mismatches": mismatches[:5]})
        if not timing_match:
            raise StageError("SRT timestamps do not match manifest actual_start/actual_end")

        wav_bytes = request_raw("GET", download_suffix(task_id + "/final.wav"), timeout=READ_TIMEOUT)
        check("wavIsRealPcmBytes", len(wav_bytes) > 1024 and wav_bytes[:4] == b"RIFF"
              and wav_bytes[8:12] == b"WAVE",
              {"bytes": len(wav_bytes), "header": wav_bytes[:12].hex()})
        if len(wav_bytes) <= 1024 or wav_bytes[:4] != b"RIFF" or wav_bytes[8:12] != b"WAVE":
            raise StageError("downloaded WAV is missing or is not a RIFF/WAVE file")

        ffprobe = find_ffprobe(model_status.get("runtime") or {})
        check("ffprobeAvailable", bool(ffprobe), ffprobe)
        if not ffprobe:
            raise StageError("ffprobe was not found")
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as probe_file:
            probe_path = probe_file.name
            probe_file.write(wav_bytes)
        try:
            probe = probe_wav(ffprobe, probe_path)
        finally:
            try:
                os.unlink(probe_path)
            except OSError:
                pass
        check("wavProbedAsAudio", bool(probe.get("codec") and probe.get("sample_rate")
                                      and probe.get("channels") and probe.get("duration")),
              probe)
        expected_duration = float(final_status.get("duration") or 0)
        check("wavDurationMatchesTask", bool(probe.get("duration")) and expected_duration > 0
              and abs(float(probe["duration"]) - expected_duration) <= 1.0,
              {"ffprobe_duration": probe.get("duration"), "task_duration": expected_duration})

        wav_sha = sha256_bytes(wav_bytes)
        srt_sha = sha256_bytes(srt_bytes)
        manifest_sha = sha256_bytes(manifest_raw)
        first_cue = cues[0] if cues else {}
        last_cue = cues[-1] if cues else {}
        srt_summary = {
            "path": "evidence/m5-voice-preview.srt",
            "byte_size": len(srt_bytes),
            "sha256": srt_sha,
            "cue_count": len(cues),
            "first_timestamp": {"start": first_cue.get("start"), "end": first_cue.get("end")},
            "last_timestamp": {"start": last_cue.get("start"), "end": last_cue.get("end")},
            "timing": srt_preview.get("timing"),
        }
        wav_summary = {
            "path": "evidence/m5-voice-preview.wav",
            "byte_size": len(wav_bytes),
            "sha256": wav_sha,
            "ffprobe": probe,
        }
        proof = {
            "authoritativeFields": TIMING_FIELDS,
            "srtRequest": {"task_id": task_id, "timing": "actual", "split_long": False},
            "srtPreviewTiming": srt_preview.get("timing"),
            "srtContentMatchesPreview": srt_text == srt_preview.get("content", ""),
            "verifiedCueCount": len(comparisons),
            "allSrtTimestampsEqualManifestActualFields": timing_match,
            "statusApiActualFieldsEqualManifest": status_matches,
            "estimatedFieldsUsedForTiming": False,
            "comparisons": comparisons,
        }
        evidence = {
            "schema": "m5-voice-manifest-evidence/1",
            "generatedAt": now_iso(),
            "baseUrl": BASE,
            "directVoiceWorkerCalls": False,
            "externalNetworkCalls": False,
            "taskId": task_id,
            "voiceId": manifest.get("voice_id"),
            "requestedVoiceId": VOICE_ID,
            "voiceMode": manifest.get("voice_mode"),
            "status": final_status.get("status"),
            "duration": final_status.get("duration"),
            "sourceText": TEXT,
            "segmentCount": len(segments),
            "timingPolicy": {
                "authoritativeFields": TIMING_FIELDS,
                "estimatedFieldsUsed": False,
                "note": "estimated_* values are planning-only and are not authoritative narration timing.",
            },
            "manifest": {
                "source": "tts_task_manifest.json",
                "retrievedVia": "/v2/api/voice/tts/download_file",
                "byte_size": len(manifest_raw),
                "sha256": manifest_sha,
                "task_id": manifest.get("task_id"),
                "voice_id": manifest.get("voice_id"),
                "status": manifest.get("status"),
                "duration": manifest.get("duration"),
                "chunk_count": len(manifest_chunks),
            },
            "chunksWithAuthoritativeTiming": timing_rows,
            "srt": srt_summary,
            "wav": wav_summary,
            "timingProof": proof,
            "checks": checks,
        }

        if failures:
            raise StageError("one or more checks failed: %s" % ", ".join(failures))

        atomic_write_bytes(WAV_PATH, wav_bytes)
        written.append("evidence/m5-voice-preview.wav")
        atomic_write_bytes(SRT_PATH, srt_bytes)
        written.append("evidence/m5-voice-preview.srt")
        atomic_write_json(MANIFEST_PATH, evidence)
        written.append("evidence/m5-voice-manifest.json")
        check("artifactsWrittenAtomically", True, written)

        report.update({
            "taskId": task_id,
            "voiceId": VOICE_ID,
            "manifestVoiceId": manifest.get("voice_id"),
            "duration": final_status.get("duration"),
            "wav": wav_summary,
            "srt": srt_summary,
            "manifestEvidence": {
                "path": "evidence/m5-voice-manifest.json",
                "byte_size": len(json.dumps(evidence, ensure_ascii=False, indent=2).encode("utf-8")) + 1,
                "sha256": sha256_bytes(json.dumps(evidence, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"),
                "manifestSourceSha256": manifest_sha,
            },
            "timingProof": proof,
            "artifacts": written,
        })
    except Exception as error:  # keep the report honest even on partial failure
        check("runCompleted", False, "%s: %s" % (type(error).__name__, error))

    failed = [item["name"] for item in checks if not item["pass"]]
    if not failed:
        status = "PASS"
    elif got_actual_timing and wav_bytes is not None:
        status = "PARTIAL"
    else:
        status = "FAIL"
    report["status"] = status
    report["assertions"] = len(checks)
    report["failed"] = failed
    report["checks"] = checks

    try:
        atomic_write_json(REPORT_PATH, report)
    except OSError as error:
        print(json.dumps({"status": "FAIL", "reportWriteError": str(error)}, ensure_ascii=True))
        return 1

    print(json.dumps({
        "status": status,
        "taskId": task_id,
        "voiceId": VOICE_ID,
        "wav": report.get("wav"),
        "srtCueCount": (report.get("srt") or {}).get("cue_count"),
        "failed": failed,
        "report": "docs/qa/m5-voice-integration.json",
    }, ensure_ascii=True))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
