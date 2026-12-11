"""C2-B2D.1 one permitted real Piper request: UTF-8 preservation proof.

ASCII-only source; Vietnamese text uses \\u escapes so the test runner cannot
mangle it before the request. Uses QA temp root and non-default port.
"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path.cwd()
HERE = Path(__file__).resolve().parent
LOGS = HERE / "TEST_LOGS"
LOGS.mkdir(parents=True, exist_ok=True)

TEXT = (
    "Xin ch\u00e0o, \u0111\u00e2y l\u00e0 ki\u1ec3m tra gi\u1ecdng "
    "\u0111\u1ecdc c\u1ee7a AI Motion Studio."
)
EXPECTED_CODEPOINTS = [hex(ord(c)) for c in TEXT]

result = {
    "text": TEXT,
    "text_codepoints": EXPECTED_CODEPOINTS,
    "text_utf8_hex": TEXT.encode("utf-8").hex(),
    "input_has_question": "?" in TEXT,
}


def port_free(port):
    s = socket.socket()
    s.settimeout(0.3)
    try:
        s.connect(("127.0.0.1", port))
        return False
    except Exception:
        return True
    finally:
        s.close()


def pid_alive(pid):
    cmd = (
        "if (Get-Process -Id %d -ErrorAction SilentlyContinue) "
        "{ 'ALIVE' } else { 'DEAD' }" % int(pid)
    )
    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command", cmd],
        capture_output=True, text=True, timeout=30,
    )
    return "ALIVE" in (r.stdout or "")


def http_json(url, body=None, timeout=30):
    data = None
    headers = {}
    if body is not None:
        data = body
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
        return r.status, json.loads(raw.decode("utf-8"))


# Pick a free non-default QA port.
port = None
for candidate in range(18132, 18140):
    if candidate != 8130 and port_free(candidate):
        port = candidate
        break
if port is None:
    result["status"] = "BLOCKED"
    result["reason"] = "no free non-default port"
    (LOGS / "utf8_real_piper.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("BLOCKED no free port")
    sys.exit(2)

qa_root = Path(os.environ.get("TEMP", os.environ.get("TMP", "."))) / (
    "AMS_QA_UTF8_REAL_%d" % int(time.time())
)
qa_root.mkdir(parents=True, exist_ok=False)
run_id = "run_utf8_real"

env = os.environ.copy()
env.update({
    "AMS_PATH_MODE": "qa",
    "AMS_QA_ROOT": str(qa_root),
    "AMS_QA_RUN_ID": run_id,
    "AMS_QA_ALLOW_WORKER_START": "1",
    "V2_VOICE_PORT": str(port),
    "HF_HUB_OFFLINE": "1",
    "TRANSFORMERS_OFFLINE": "1",
    "PYTHONDONTWRITEBYTECODE": "1",
})

result.update({"port": port, "qa_root": str(qa_root), "run_id": run_id})

service = str(ROOT / "tools" / "m5_voice_service.py")

start = subprocess.run(
    [sys.executable, service, "start"],
    cwd=str(ROOT), capture_output=True, text=True, env=env, timeout=180,
)
result["start"] = {"rc": start.returncode, "stdout": start.stdout, "stderr": start.stderr}
if start.returncode != 0:
    result["status"] = "START_FAILED"
    (LOGS / "utf8_real_piper.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("START_FAILED", start.returncode)
    sys.exit(3)

try:
    status = subprocess.run(
        [sys.executable, service, "status"],
        cwd=str(ROOT), capture_output=True, text=True, env=env, timeout=60,
    )
    result["status_cmd"] = {"rc": status.returncode, "stdout": status.stdout, "stderr": status.stderr}

    health_code, health_body = http_json("http://127.0.0.1:%d/tts/health" % port)
    result["health"] = {"code": health_code, "body": health_body}

    payload = {
        "text": TEXT,
        "voice_mode": "low",
        "voice_id": "minhquang",
        "speed": 1.0,
        "normalize_audio": True,
        "output_format": "wav",
    }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    result["request_body_utf8_hex"] = body.hex()
    gen_code, gen_body = http_json(
        "http://127.0.0.1:%d/tts/generate" % port, body=body, timeout=60
    )
    result["generate"] = {"code": gen_code, "body": gen_body}
    task_id = (gen_body or {}).get("task_id")

    task = None
    if task_id:
        deadline = time.time() + 120
        while time.time() < deadline:
            try:
                code, task = http_json(
                    "http://127.0.0.1:%d/tts/status/%s" % (port, task_id), timeout=30
                )
            except Exception as exc:
                task = {"error": str(exc)}
            st = (task or {}).get("status")
            if st in ("done", "chunks_done", "error", "failed", "paused"):
                break
            time.sleep(0.5)
        result["task_final"] = task

        task_dir = (
            qa_root / run_id / "modules" / "voice" / "data" / "audio" / task_id
        )
        manifest_path = task_dir / "tts_task_manifest.json"
        segments_path = task_dir / "segments.json"
        result["task_dir"] = str(task_dir)
        result["manifest_exists"] = manifest_path.exists()
        result["segments_exists"] = segments_path.exists()

        manifest = None
        if manifest_path.exists():
            raw = manifest_path.read_bytes()
            result["manifest_bytes_len"] = len(raw)
            result["manifest_has_bom"] = raw.startswith(b"\xef\xbb\xbf")
            manifest = json.loads(raw.decode("utf-8"))
            result["manifest_text"] = manifest.get("text")
            result["manifest_text_exact"] = manifest.get("text") == TEXT
            result["manifest_text_codepoints"] = [
                hex(ord(c)) for c in (manifest.get("text") or "")
            ]
            result["manifest_has_question"] = "?" in (manifest.get("text") or "")
            chunks = manifest.get("chunks") or []
            result["manifest_chunk_count"] = len(chunks)
            if chunks:
                chunk0 = chunks[0]
                result["chunk0_text"] = chunk0.get("text")
                result["chunk0_text_exact"] = chunk0.get("text") == TEXT
                result["chunk0_gen_text"] = chunk0.get("gen_text")
                result["chunk0_gen_text_exact"] = chunk0.get("gen_text") == TEXT
                result["chunk0_has_question"] = "?" in (chunk0.get("text") or "")
                result["chunk0_codepoints"] = [
                    hex(ord(c)) for c in (chunk0.get("text") or "")
                ]
                result["chunk0_audio_path"] = chunk0.get("audio_path")
                result["chunk0_status"] = chunk0.get("status")

        if segments_path.exists():
            seg_raw = segments_path.read_bytes()
            result["segments_bytes_len"] = len(seg_raw)
            segments = json.loads(seg_raw.decode("utf-8"))
            result["segments_count"] = len(segments)
            if segments:
                result["segment0_text"] = segments[0].get("text")
                result["segment0_text_exact"] = segments[0].get("text") == TEXT
                result["segment0_has_question"] = "?" in (segments[0].get("text") or "")
                result["segment0_codepoints"] = [
                    hex(ord(c)) for c in (segments[0].get("text") or "")
                ]

        wav = task_dir / "chunk_0.wav"
        result["chunk_wav_exists"] = wav.exists()
        if wav.exists():
            result["chunk_wav_size"] = wav.stat().st_size
finally:
    stop = subprocess.run(
        [sys.executable, service, "stop"],
        cwd=str(ROOT), capture_output=True, text=True, env=env, timeout=60,
    )
    result["stop"] = {"rc": stop.returncode, "stdout": stop.stdout, "stderr": stop.stderr}
    stop_payload = {}
    try:
        stop_payload = json.loads(stop.stdout.strip().splitlines()[-1])
    except Exception:
        pass
    stopped_pid = stop_payload.get("pid")
    time.sleep(1.5)
    result["port_open_after_stop"] = not port_free(port)
    result["pid_after_stop"] = stopped_pid
    result["pid_alive_after_stop"] = pid_alive(stopped_pid) if stopped_pid else None
    result["state_file_exists_after_stop"] = (
        qa_root / run_id / "run" / "voice-service.json"
    ).exists()

checks = {
    "manifest_text_exact": result.get("manifest_text_exact") is True,
    "chunk0_text_exact": result.get("chunk0_text_exact") is True,
    "chunk0_gen_text_exact": result.get("chunk0_gen_text_exact") is True,
    "segment0_text_exact": result.get("segment0_text_exact") is True,
    "no_question_marks": not any([
        result.get("manifest_has_question"),
        result.get("chunk0_has_question"),
        result.get("segment0_has_question"),
    ]),
    "stop_rc_zero": result.get("stop", {}).get("rc") == 0,
    "pid_dead_after_stop": result.get("pid_alive_after_stop") is False,
    "port_closed_after_stop": result.get("port_open_after_stop") is False,
}
result["checks"] = checks
result["status"] = "PASS" if all(checks.values()) else "FAIL"
(LOGS / "utf8_real_piper.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps({
    "status": result["status"],
    "task_id": (result.get("generate", {}).get("body") or {}).get("task_id"),
    "manifest_text_exact": checks["manifest_text_exact"],
    "chunk0_text_exact": checks["chunk0_text_exact"],
    "segment0_text_exact": checks["segment0_text_exact"],
    "stop_rc": result.get("stop", {}).get("rc"),
    "pid_alive_after_stop": result.get("pid_alive_after_stop"),
    "port_open_after_stop": result.get("port_open_after_stop"),
    "qa_root": str(qa_root),
}, ensure_ascii=True))
sys.exit(0 if result["status"] == "PASS" else 4)
