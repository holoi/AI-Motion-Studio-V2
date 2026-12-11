#!/usr/bin/env python3
"""Gate C: real Piper TTS plan, raw vs trimmed WAV measurement."""
import hashlib
import json
import re
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

HOST = "http://127.0.0.1:18141"
EVID = Path(__file__).resolve().parents[1]
QA_RUN = Path(r"D:\AMS_QA_STAGE1B3\20261211-194039-full-qa")
AUDIO_ROOT = QA_RUN / "modules" / "voice" / "data" / "audio"

LINES = [
    ("binh", "ngochuyen", "Chào bạn, hôm nay trời đẹp quá, chúng ta cùng đi dạo nhé.", 0.35, "scene1"),
    ("an", "minhquang", "Ừ, đi thôi!", 0.50, "scene1"),
    ("binh", "ngochuyen", "Nhưng mà bạn đã chuẩn bị đủ đồ ăn và nước uống cho chuyến đi chưa?", 0.35, "scene1"),
    ("an", "minhquang", "Mình chuẩn bị rồi, chỉ cần mang thêm một chiếc áo khoác mỏng thôi.", 0.50, "scene2"),
    ("binh", "ngochuyen", "Vậy thì tốt quá, mình sẽ đợi bạn ở trước cổng công viên lúc chín giờ.", 0.40, "scene2"),
    ("an", "minhquang", "Được, hẹn gặp bạn ở đó, nhớ mang theo điện thoại để liên lạc nhé!", 1.00, "scene2"),
]


def http_json(path, payload=None, timeout=30):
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
        ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
         "stream=sample_rate,channels,codec_name:format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, timeout=30,
    )
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-400:])
    data = json.loads(out.stdout)
    stream = (data.get("streams") or [{}])[0]
    return {
        "sample_rate": int(stream.get("sample_rate") or 0),
        "channels": int(stream.get("channels") or 0),
        "codec": stream.get("codec_name"),
        "duration": float((data.get("format") or {}).get("duration") or 0.0),
    }


def silence(path, threshold_db=-35.0, min_ms=50):
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
         f"silencedetect=noise={threshold_db}dB:d={min_ms / 1000:g}", "-f", "null", "-"],
        capture_output=True, text=True, timeout=60,
    )
    text = out.stderr
    starts = [float(v) for v in re.findall(r"silence_start:\s*(-?[0-9.]+)", text)]
    ends = [float(v) for v in re.findall(r"silence_end:\s*([0-9.]+)", text)]
    return starts, ends


def silence_metrics(path):
    info = probe(path)
    starts, ends = silence(path)
    duration = info["duration"]
    leading = 0.0
    if starts and starts[0] <= 0.05 and ends:
        leading = ends[0]
    trailing = 0.0
    if starts:
        last_start = starts[-1]
        last_end = ends[-1] if len(ends) == len(starts) else None
        if last_end is None or last_end >= duration - 0.08:
            trailing = max(0.0, duration - last_start)
    speech = max(0.0, duration - leading - trailing)
    return {
        **info,
        "file_size": Path(path).stat().st_size,
        "sha256": sha256(path),
        "leading_silence": round(leading, 3),
        "trailing_silence": round(trailing, 3),
        "speech_duration_measured": round(speech, 3),
        "silence_starts": starts,
        "silence_ends": ends,
    }


def main():
    segments = []
    for speaker, voice, text, pause, scene in LINES:
        item = {
            "text": text + (" " if speaker != "an" or text != LINES[-1][2] else ""),
            "voice_id": voice,
            "speed": 1.0,
            "pause_after": pause,
            "emotion": "tu_nhien",
        }
        segments.append(item)
    # Ensure the final segment has no trailing space and source text is exact.
    segments[-1]["text"] = LINES[-1][2]
    source_text = "".join(item["text"] for item in segments)
    plan = {
        "source_text": source_text,
        "voice_mode": "low",
        "voice_id": "ngochuyen",
        "output_format": "mp3",
        "normalize": False,
        "clean": False,
        "normalize_audio": True,
        "speed": 1.0,
        "segments": segments,
    }
    metadata = {
        "characters": [
            {"instance": "binh", "name": "Bình", "assetId": "young_woman", "voiceId": "ngochuyen"},
            {"instance": "an", "name": "An", "assetId": "young_man", "voiceId": "minhquang"},
        ],
        "scenes": [
            {"id": "scene1", "background": "living-room", "lineIndexes": [0, 1, 2]},
            {"id": "scene2", "background": "kitchen", "lineIndexes": [3, 4, 5]},
        ],
        "lines": [
            {"index": i, "speaker": speaker, "voiceId": voice, "text": text,
             "pauseAfter": pause, "scene": scene, "length": len(text)}
            for i, (speaker, voice, text, pause, scene) in enumerate(LINES)
        ],
        "plan": plan,
    }
    (EVID / "GATE_C_PLAN.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    status_code, response = http_json("/tts/generate-plan", plan)
    print("generate-plan", status_code, response)
    task_id = response["task_id"]
    (EVID / "GATE_C_TASK_ID.txt").write_text(task_id + "\n", encoding="utf-8")

    deadline = time.time() + 300
    status = None
    while time.time() < deadline:
        _, status = http_json(f"/tts/status/{task_id}")
        print("poll", status.get("status"), status.get("stage"), status.get("progress"),
              status.get("summary"))
        if status.get("status") in {"chunks_done", "done", "error", "partial"}:
            break
        time.sleep(2)
    else:
        raise SystemExit("Gate C timeout waiting for generation")
    (EVID / "GATE_C_STATUS_RAW.json").write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    if status.get("status") not in {"chunks_done", "done"}:
        raise SystemExit(f"Gate C FAIL: task status {status.get('status')} error={status.get('error')}")

    task_dir = AUDIO_ROOT / task_id
    manifest_path = task_dir / "tts_task_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
    if not manifest:
        raise SystemExit(f"Gate C FAIL: manifest missing at {manifest_path}")
    (EVID / "GATE_C_MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    chunks_by_index = {int(c["index"]): c for c in manifest.get("chunks") or []}

    records = []
    for i, (speaker, voice, text, pause, scene) in enumerate(LINES):
        raw = task_dir / f"chunk_{i}.raw.wav"
        processed = task_dir / f"chunk_{i}.wav"
        if not raw.is_file() or not processed.is_file():
            raise SystemExit(f"Gate C FAIL: missing WAV pair for chunk {i}: {raw.exists()} {processed.exists()}")
        chunk = chunks_by_index.get(i, {})
        records.append({
            "index": i,
            "speaker": speaker,
            "voice_id": voice,
            "scene": scene,
            "text": text,
            "pause_after": pause,
            "raw": silence_metrics(raw),
            "processed": silence_metrics(processed),
            "manifest": {
                "speech_duration": chunk.get("speech_duration"),
                "duration": chunk.get("duration"),
                "raw_audio_path": chunk.get("raw_audio_path"),
                "trim_info": chunk.get("trim_info"),
                "audio_path": chunk.get("audio_path"),
                "pause_baked_in": chunk.get("pause_baked_in"),
            },
        })
        r, p = records[-1]["raw"], records[-1]["processed"]
        records[-1]["comparison"] = {
            "raw_minus_processed_duration": round(r["duration"] - p["duration"], 3),
            "trim_info_trimmed_ms": (chunk.get("trim_info") or {}).get("trimmed_ms"),
            "processed_trailing_silence": p["trailing_silence"],
            "raw_trailing_silence": r["trailing_silence"],
            "trailing_reduction": round(r["trailing_silence"] - p["trailing_silence"], 3),
            "pad_samples_ms": (
                (chunk.get("trim_info") or {}).get("processed_duration_ms", 0) -
                (chunk.get("trim_info") or {}).get("speech_end_ms", 0)
                if (chunk.get("trim_info") or {}).get("trimmed") else None
            ),
            "pad_policy_ms": (chunk.get("trim_info") or {}).get("pad_ms"),
        }

    trimmed = [r for r in records if (r["manifest"]["trim_info"] or {}).get("trimmed")]
    checks = {
        "chunk_count": len(records) == 6,
        "both_voices_used": {r["voice_id"] for r in records} == {"minhquang", "ngochuyen"},
        "two_characters": len({r["speaker"] for r in records}) == 2,
        "two_scenes": len({r["scene"] for r in records}) == 2,
        "four_or_more_dialogues": len(records) >= 4,
        "diacritics_present": all(re.search(r"[ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]", r["text"].lower()) for r in records),
        "punctuation_present": all(re.search(r"[,.!?]", r["text"]) for r in records),
        "short_and_long_sentences": min(len(r["text"]) for r in records) < 20 and max(len(r["text"]) for r in records) > 60,
        "all_raw_processed_pairs": True,
        "at_least_four_trimmed": len(trimmed) >= 4,
        "all_trimmed_reduce_trailing": all(r["comparison"]["raw_minus_processed_duration"] > 0.04 for r in trimmed),
        "pad_policy_120ms_samples": all(
            r["comparison"]["pad_policy_ms"] == 120 and r["comparison"]["pad_samples_ms"] == 120
            for r in trimmed),
        "independent_trailing_reduced": all(r["comparison"]["trailing_reduction"] >= 0.3 for r in trimmed),
        "speech_preserved": all(r["processed"]["speech_duration_measured"] > 0.4 for r in records),
        "manifest_trim_matches_wav": all(
            abs(float((r["manifest"]["trim_info"] or {}).get("trimmed_ms") or 0) -
                r["comparison"]["raw_minus_processed_duration"] * 1000) <= 60
            for r in trimmed),
        "no_pause_baked_in": all(r["manifest"]["pause_baked_in"] is False for r in records),
    }
    result = {
        "gate": "C",
        "task_id": task_id,
        "task_dir": str(task_dir),
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "checks": checks,
        "trimmed_chunks": len(trimmed),
        "records": records,
    }
    result["pass"] = all(checks.values())
    (EVID / "GATE_C_RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"gate": "C", "pass": result["pass"], "checks": checks,
                      "trimmed": len(trimmed), "task_id": task_id}, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
