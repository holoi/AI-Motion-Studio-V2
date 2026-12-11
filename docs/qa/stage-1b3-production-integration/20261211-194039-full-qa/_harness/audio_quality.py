#!/usr/bin/env python3
"""Measure final audio quality and create listening samples (review stays pending)."""
import array
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

EVID = Path(__file__).resolve().parents[1]
QA_RUN = Path(r"D:\AMS_QA_STAGE1B3\20261211-194039-full-qa")
TASK_ID = (EVID / "GATE_C_TASK_ID.txt").read_text(encoding="utf-8").strip()
TASK_DIR = QA_RUN / "modules" / "voice" / "data" / "audio" / TASK_ID
SAMPLES = EVID / "audio_samples"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_name,sample_rate,channels,bit_rate:format=duration,size",
         "-of", "json", str(path)], capture_output=True, text=True, timeout=30)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-400:])
    data = json.loads(out.stdout)
    stream = (data.get("streams") or [{}])[0]
    return {
        "codec": stream.get("codec_name"),
        "sample_rate": int(stream.get("sample_rate") or 0),
        "channels": int(stream.get("channels") or 0),
        "bit_rate": int(stream.get("bit_rate") or 0),
        "duration": float((data.get("format") or {}).get("duration") or 0.0),
        "size": int((data.get("format") or {}).get("size") or 0),
        "sha256": sha256(path),
        "file": str(path),
    }


def probe_audio(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
         "stream=codec_name,sample_rate,channels:format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, timeout=30)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-400:])
    data = json.loads(out.stdout)
    stream = (data.get("streams") or [{}])[0]
    return {
        "codec": stream.get("codec_name"),
        "sample_rate": int(stream.get("sample_rate") or 0),
        "channels": int(stream.get("channels") or 0),
        "duration": float((data.get("format") or {}).get("duration") or 0.0),
    }


def read_wav(path):
    import wave
    with wave.open(str(path), "rb") as handle:
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        rate = handle.getframerate()
        frames = handle.readframes(handle.getnframes())
    if width != 2:
        raise RuntimeError(f"unsupported sample width {width}")
    samples = array.array("h")
    samples.frombytes(frames)
    if channels > 1:
        mono = [sum(samples[i:i + channels]) / channels for i in range(0, len(samples), channels)]
    else:
        mono = list(samples)
    return mono, rate


def window(mono, rate, start, end):
    a = max(0, int(start * rate))
    b = min(len(mono), int(end * rate))
    return mono[a:b] if b > a else []


def stats(mono, rate, start=None, end=None):
    window_samples = mono if start is None else window(mono, rate, start, end)
    if not window_samples:
        return {"rms_dbfs": -120.0, "peak_dbfs": -120.0, "samples": 0}
    peak = max(abs(v) for v in window_samples)
    rms = math.sqrt(sum(v * v for v in window_samples) / len(window_samples))
    return {
        "rms_dbfs": round(20 * math.log10(max(rms / 32768.0, 1e-12)), 2),
        "peak_dbfs": round(20 * math.log10(max(peak / 32768.0, 1e-12)), 2),
        "samples": len(window_samples),
    }


def loudnorm(path):
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
         "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, timeout=120)
    text = out.stderr
    match = re.findall(r"\{\s*\"input_i\".*?\}", text, re.S)
    if not match:
        return {"error": (out.stderr or "")[-400:]}
    data = json.loads(match[-1])
    return {
        "integrated_lufs": float(data["input_i"]),
        "true_peak_dbtp": float(data["input_tp"]),
        "loudness_range_lu": float(data["input_lra"]),
        "threshold_lufs": float(data["input_thresh"]),
    }


def make_sample(source, name, start, end):
    target = SAMPLES / name
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{start:.3f}",
         "-to", f"{end:.3f}", "-i", str(source), "-c:a", "libmp3lame", "-b:a", "128k", str(target)],
        check=True, timeout=120)
    return {"file": target.name, "start": round(start, 3), "end": round(end, 3),
            "duration": round(end - start, 3), "bytes": target.stat().st_size, "sha256": sha256(target)}


def main():
    SAMPLES.mkdir(parents=True, exist_ok=True)
    final_wav = TASK_DIR / "final.wav"
    final_mp3 = TASK_DIR / "final.mp3"
    manifest = json.loads((TASK_DIR / "tts_task_manifest.json").read_text(encoding="utf-8"))
    chunks = sorted(manifest.get("chunks") or [], key=lambda c: int(c["index"]))

    wav = probe(final_wav)
    mp3 = probe(final_mp3)
    mono, rate = read_wav(final_wav)
    overall = stats(mono, rate)
    dc = sum(mono) / max(1, len(mono)) / 32768.0
    clipped = sum(1 for v in mono if abs(v) >= 32767)

    chunk_rows = []
    for chunk in chunks:
        a = float(chunk.get("actual_start") or 0)
        b = float(chunk.get("actual_end") or 0)
        speech = stats(mono, rate, a + 0.08, max(a + 0.12, b - 0.08))
        chunk_rows.append({
            "index": int(chunk["index"]),
            "voice_id": chunk.get("voice_id"),
            "start": round(a, 3), "end": round(b, 3),
            "speech_duration": chunk.get("speech_duration"),
            "pause_after": chunk.get("pause_after"),
            "speech": speech,
            "silent": speech["rms_dbfs"] <= -50.0,
        })

    pauses = []
    for i in range(len(chunks) - 1):
        a = float(chunks[i]["actual_end"])
        b = float(chunks[i + 1]["actual_start"])
        pauses.append({"after_chunk": i, "start": round(a, 3), "end": round(b, 3),
                       "duration": round(b - a, 3), **stats(mono, rate, a + 0.005, max(a + 0.01, b - 0.005))})

    port_mp4 = EVID / "renders" / "GATE_E_vertical_1080x1920.mp4"
    land_mp4 = EVID / "renders" / "GATE_F_landscape_1280x720.mp4"
    port_audio = probe_audio(port_mp4)
    land_audio = probe_audio(land_mp4)
    loudness = {
        "final_wav": loudnorm(final_wav),
        "final_mp3": loudnorm(final_mp3),
        "gate_e_mp4_audio": {**loudnorm(port_mp4), **port_audio},
        "gate_f_mp4_audio": {**loudnorm(land_mp4), **land_audio},
    }

    duration = wav["duration"]
    samples = [
        make_sample(final_mp3, "listen_01_scene1.mp3", 0.0, 9.5),
        make_sample(final_mp3, "listen_02_scene2.mp3", 9.5, 17.0),
        make_sample(final_mp3, "listen_03_tail.mp3", 17.0, duration),
    ]

    checks = {
        "final_wav_22050_mono": wav["sample_rate"] == 22050 and wav["channels"] == 1,
        "final_mp3_44100_mono": mp3["sample_rate"] == 44100 and mp3["channels"] == 1,
        "wav_mp3_duration_match": abs(wav["duration"] - mp3["duration"]) <= 0.05,
        "no_sample_clipping": clipped == 0,
        "true_peak_below_0dbfs": loudness["final_wav"]["true_peak_dbtp"] < -0.1,
        "overall_audio_not_silent": overall["rms_dbfs"] >= -40.0,
        "all_six_chunks_audible": len(chunk_rows) == 6 and all(not c["silent"] for c in chunk_rows),
        "all_pause_windows_silent": all(p["rms_dbfs"] <= -50.0 for p in pauses),
        "portrait_mp4_audio_duration_matches": abs(port_audio["duration"] - duration) <= 0.05,
        "landscape_mp4_audio_duration_matches": abs(land_audio["duration"] - duration) <= 0.05,
        "three_listening_samples": len(samples) == 3,
    }

    result = {
        "gate": "audio-quality",
        "task_id": TASK_ID,
        "final_wav": wav,
        "final_mp3": mp3,
        "overall": {**overall, "dc_offset": round(dc, 6), "clipped_samples": clipped,
                    "duration": round(duration, 6)},
        "loudness": loudness,
        "chunks": chunk_rows,
        "pauses": pauses,
        "listening_samples": samples,
        "checks": checks,
        "technical_pass": all(checks.values()),
        "audio_listening_review": "PENDING_USER",
        "notes": [
            "Loudness is measured, not normalized to a delivery target.",
            "Listening samples are excerpts of the actual merged final.mp3 used by both renders.",
            "Audio listening acceptance must be confirmed by the user.",
        ],
    }
    (EVID / "AUDIO_QUALITY.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                            encoding="utf-8")
    print(json.dumps({"checks": checks, "overall": result["overall"], "loudness": loudness,
                      "samples": [s["file"] for s in samples]}, ensure_ascii=False, indent=2))
    return 0 if result["technical_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
