#!/usr/bin/env python3
"""Gate D: merge chunks and verify pause/timeline integrity from final WAV."""
import array
import hashlib
import json
import math
import re
import subprocess
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

HOST = "http://127.0.0.1:18141"
EVID = Path(__file__).resolve().parents[1]
QA_RUN = Path(r"D:\AMS_QA_STAGE1B3\20261211-194039-full-qa")
AUDIO_ROOT = QA_RUN / "modules" / "voice" / "data" / "audio"
TASK_ID = (EVID / "GATE_C_TASK_ID.txt").read_text(encoding="utf-8").strip()


def http_json(path, payload=None, timeout=120):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(HOST + path, data=data, headers=headers, method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.status, json.loads(response.read().decode("utf-8"))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_name,sample_rate,channels,width,height,avg_frame_rate:format=duration,bit_rate",
         "-of", "json", str(path)], capture_output=True, text=True, timeout=30)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-400:])
    data = json.loads(out.stdout)
    stream = (data.get("streams") or [{}])[0]
    return {
        "codec": stream.get("codec_name"),
        "sample_rate": int(stream.get("sample_rate") or 0),
        "channels": int(stream.get("channels") or 0),
        "duration": float((data.get("format") or {}).get("duration") or 0.0),
        "bit_rate": int((data.get("format") or {}).get("bit_rate") or 0),
    }


def wav_info(path):
    with wave.open(str(path), "rb") as handle:
        return {
            "channels": handle.getnchannels(),
            "sample_width": handle.getsampwidth(),
            "frame_rate": handle.getframerate(),
            "frames": handle.getnframes(),
            "duration": handle.getnframes() / handle.getframerate(),
        }


def read_wav(path):
    with wave.open(str(path), "rb") as handle:
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        rate = handle.getframerate()
        frames = handle.readframes(handle.getnframes())
    if width == 2:
        samples = array.array("h")
        samples.frombytes(frames)
        if channels > 1:
            mono = [sum(samples[i:i + channels]) / channels for i in range(0, len(samples), channels)]
        else:
            mono = list(samples)
        scale = 32768.0
    else:
        raise RuntimeError(f"unsupported sample width: {width}")
    return mono, rate, scale


def rms_db(samples, start_s, end_s, rate, scale):
    a = max(0, int(start_s * rate))
    b = min(len(samples), int(end_s * rate))
    if b <= a:
        return -120.0
    window = samples[a:b]
    rms = math.sqrt(sum(v * v for v in window) / len(window)) / scale
    return 20 * math.log10(max(rms, 1e-12))


def silence(path, threshold_db=-35.0, min_ms=50):
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
         f"silencedetect=noise={threshold_db}dB:d={min_ms / 1000:g}", "-f", "null", "-"],
        capture_output=True, text=True, timeout=60)
    text = out.stderr
    starts = [float(v) for v in re.findall(r"silence_start:\s*(-?[0-9.]+)", text)]
    ends = [float(v) for v in re.findall(r"silence_end:\s*([0-9.]+)", text)]
    return starts, ends


def srt_cues(path):
    text = path.read_text(encoding="utf-8")
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [line for line in block.splitlines() if line.strip()]
        if len(lines) < 3:
            continue
        match = re.match(r"(\d+):(\d+):(\d+),(\d+)\s*-->\s*(\d+):(\d+):(\d+),(\d+)", lines[1])
        if not match:
            continue
        g = [int(v) for v in match.groups()]
        cues.append({
            "index": int(lines[0]),
            "start": g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000,
            "end": g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000,
            "text": " ".join(lines[2:]),
        })
    return cues


def main():
    _, merged = http_json("/tts/merge", {
        "task_id": TASK_ID, "output_format": "wav", "fade_edges": True,
        "volume_match": True, "crossfade": False, "compressor": False,
    })
    print("merge", merged)
    deadline = time.time() + 120
    status = None
    while time.time() < deadline:
        _, status = http_json(f"/tts/status/{TASK_ID}")
        print("poll", status.get("status"), status.get("stage"), status.get("duration"))
        if status.get("status") in {"done", "error"}:
            break
        time.sleep(2)
    if not status or status.get("status") != "done":
        raise SystemExit(f"Gate D FAIL: merge status {status.get('status') if status else None} error={status.get('error') if status else None}")
    (EVID / "GATE_D_STATUS_RAW.json").write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")

    task_dir = AUDIO_ROOT / TASK_ID
    manifest = json.loads((task_dir / "tts_task_manifest.json").read_text(encoding="utf-8"))
    (EVID / "GATE_D_MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    chunks = sorted(manifest.get("chunks") or [], key=lambda c: int(c["index"]))
    plan = json.loads((EVID / "GATE_C_PLAN.json").read_text(encoding="utf-8"))

    final_wav = task_dir / "final.wav"
    final_mp3 = task_dir / "final.mp3"
    final_srt = task_dir / "final.srt"
    if not all(p.is_file() for p in (final_wav, final_mp3, final_srt)):
        raise SystemExit("Gate D FAIL: final wav/mp3/srt missing")

    wav_meta = wav_info(final_wav)
    probe_meta = probe(final_wav)
    mp3_meta = probe(final_mp3)
    samples, rate, scale = read_wav(final_wav)
    starts, ends = silence(final_wav)

    chunks_check = []
    for i, c in enumerate(chunks):
        a, b = float(c.get("actual_start") or 0), float(c.get("actual_end") or 0)
        speech = float(c.get("speech_duration") or 0)
        pause = float(c.get("pause_after") or 0)
        expected_next = b + pause
        next_start = float(chunks[i + 1].get("actual_start") or 0) if i + 1 < len(chunks) else None
        speech_window = (a + 0.08, max(a + 0.12, b - 0.08))
        chunks_check.append({
            "index": int(c["index"]),
            "voice_id": c.get("voice_id"),
            "text": c.get("text"),
            "actual_start": a,
            "actual_end": b,
            "speech_duration": speech,
            "pause_after": pause,
            "next_start": next_start,
            "gap_to_next": round(next_start - b, 3) if next_start is not None else None,
            "gap_matches_pause": (abs(next_start - b - pause) <= 0.005) if next_start is not None else True,
            "speech_span_matches": abs((b - a) - speech) <= 0.003,
            "pause_baked_in": bool(c.get("pause_baked_in")),
            "speech_rms_db": round(rms_db(samples, speech_window[0], speech_window[1], rate, scale), 2),
            "tail_pad_rms_db": round(rms_db(samples, max(a, b - 0.10), b, rate, scale), 2),
        })

    gaps = []
    for i in range(len(chunks) - 1):
        a = float(chunks[i]["actual_end"])
        b = float(chunks[i + 1]["actual_start"])
        gaps.append({
            "after_chunk": i,
            "gap_start": a,
            "gap_end": b,
            "gap_duration": round(b - a, 3),
            "expected_pause": float(chunks[i].get("pause_after") or 0),
            "rms_db": round(rms_db(samples, a + 0.005, max(a + 0.01, b - 0.005), rate, scale), 2),
        })

    last = chunks[-1]
    last_end = float(last["actual_end"])
    last_pause = float(last.get("pause_after") or 0)
    final_tail = wav_meta["duration"] - last_end
    tail_rms = rms_db(samples, last_end + 0.005, wav_meta["duration"] - 0.005, rate, scale)
    cues = srt_cues(final_srt)

    checks = {
        "six_chunks_in_order": [int(c["index"]) for c in chunks] == list(range(6)),
        "speaker_order_preserved": all(
            str(c.get("voice_id")) == plan["lines"][i]["voiceId"] for i, c in enumerate(chunks)),
        "text_order_preserved": all(
            str(c.get("text")).strip() == plan["lines"][i]["text"].strip() for i, c in enumerate(chunks)),
        "timeline_starts_at_zero": abs(float(chunks[0]["actual_start"])) <= 0.001,
        "speech_span_matches_all": all(c["speech_span_matches"] for c in chunks_check),
        "gaps_match_pause_all": all(c["gap_matches_pause"] for c in chunks_check),
        "no_overlap": all((c["gap_to_next"] is None or c["gap_to_next"] >= -0.001) for c in chunks_check),
        "no_double_pause": all((c["gap_to_next"] is None or c["gap_to_next"] <= c["pause_after"] + 0.005) for c in chunks_check),
        "pause_windows_silent": all(g["rms_db"] <= -50.0 for g in gaps),
        "speech_windows_present": all(c["speech_rms_db"] >= -40.0 for c in chunks_check),
        "final_wav_duration_matches_timeline": abs(wav_meta["duration"] - (last_end + last_pause)) <= 0.06,
        "final_tail_matches_last_pause": abs(final_tail - last_pause) <= 0.06,
        "final_tail_silent": tail_rms <= -50.0,
        "srt_has_six_cues": len(cues) == 6,
        "srt_times_match_chunks": len(cues) == len(chunks) and all(
            abs(cues[i]["start"] - float(chunks[i]["actual_start"])) <= 0.01 and
            abs(cues[i]["end"] - float(chunks[i]["actual_end"])) <= 0.01
            for i in range(len(chunks))),
        "srt_text_matches_chunks": len(cues) == len(chunks) and all(
            cues[i]["text"].strip() == str(chunks[i]["text"]).strip().replace("\n", " ")
            for i in range(len(chunks))),
        "final_wav_rate_channels": (wav_meta["frame_rate"], wav_meta["channels"]) == (22050, 1),
        "final_mp3_present": mp3_meta["codec"] == "mp3" and mp3_meta["channels"] == 1,
        "srt_present": final_srt.stat().st_size > 0,
    }
    result = {
        "gate": "D",
        "task_id": TASK_ID,
        "pass": all(checks.values()),
        "checks": checks,
        "final_wav": {**wav_meta, **probe_meta, "file_size": final_wav.stat().st_size, "sha256": sha256(final_wav)},
        "final_mp3": {**mp3_meta, "file_size": final_mp3.stat().st_size, "sha256": sha256(final_mp3)},
        "final_srt": {"file_size": final_srt.stat().st_size, "sha256": sha256(final_srt)},
        "chunks": chunks_check,
        "gaps": gaps,
        "final_tail_seconds": round(final_tail, 3),
        "final_tail_rms_db": round(tail_rms, 2),
        "srt_cues": cues,
        "silencedetect": {"threshold_db": -35.0, "starts": starts, "ends": ends},
    }
    (EVID / "GATE_D_RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    gate_c = json.loads((EVID / "GATE_C_RESULT.json").read_text(encoding="utf-8"))
    timing = {
        "stage": "1B.3",
        "task_id": TASK_ID,
        "gate_c": {
            "checks": gate_c["checks"],
            "trimmed_chunks": gate_c["trimmed_chunks"],
            "chunks": [
                {"index": r["index"], "voice_id": r["voice_id"], "speaker": r["speaker"],
                 "raw": r["raw"], "processed": r["processed"],
                 "trim_info": r["manifest"]["trim_info"], "comparison": r["comparison"]}
                for r in gate_c["records"]
            ],
        },
        "gate_d": {"checks": checks, "chunks": chunks_check, "gaps": gaps,
                   "final_wav": result["final_wav"], "final_tail_seconds": result["final_tail_seconds"],
                   "final_tail_rms_db": result["final_tail_rms_db"], "srt_cues": cues},
    }
    (EVID / "AUDIO_TIMING.json").write_text(json.dumps(timing, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"gate": "D", "pass": result["pass"], "checks": checks,
                      "duration": wav_meta["duration"], "tail": round(final_tail, 3),
                      "task_id": TASK_ID}, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
