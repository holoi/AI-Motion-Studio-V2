#!/usr/bin/env python3
"""Offline-first preflight for the single V2 launcher."""

import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE_ROOT = os.path.join(ROOT, "modules", "voice")
VOICE_PY = os.path.join(VOICE_ROOT, ".venv", "Scripts", "python.exe")
MODELS = {
    "minhquang": os.path.join(VOICE_ROOT, "models", "piper", "minhquang.onnx"),
    "ngochuyen": os.path.join(VOICE_ROOT, "models", "piper", "ngochuyen.onnx"),
}


def sha256(path, limit=None):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
            if limit is not None:
                limit -= len(block)
                if limit <= 0:
                    break
    return digest.hexdigest()


def check(name, ok, detail):
    return {"name": name, "status": "PASS" if ok else "FAIL", "detail": detail}


def main():
    checks = []
    checks.append(check("project_root", os.path.isdir(os.path.join(ROOT, "v2")), ROOT))
    checks.append(check("python", True, sys.version.split()[0] + " " + sys.executable))
    checks.append(check("voice_venv", os.path.isfile(VOICE_PY), VOICE_PY))
    if os.path.isfile(VOICE_PY):
        try:
            done = subprocess.run(
                [VOICE_PY, "-c", "import fastapi,uvicorn,pydub,onnxruntime,numpy,piper; print('ok')"],
                capture_output=True, text=True, timeout=30,
            )
            checks.append(check("voice_dependencies", done.returncode == 0,
                                (done.stdout or done.stderr).strip()[:300]))
        except (OSError, subprocess.SubprocessError) as error:
            checks.append(check("voice_dependencies", False, str(error)[:300]))
    for voice, path in MODELS.items():
        exists = os.path.isfile(path) and os.path.getsize(path) > 1_000_000
        detail = {"path": os.path.relpath(path, ROOT), "bytes": os.path.getsize(path) if os.path.isfile(path) else 0}
        if exists and "--hash" in sys.argv:
            detail["sha256"] = sha256(path)
        checks.append(check("model_" + voice, exists, detail))
        config = path + ".json"
        checks.append(check("model_config_" + voice, os.path.isfile(config), os.path.relpath(config, ROOT)))
    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    checks.append(check("ffmpeg", bool(ffmpeg), ffmpeg or "missing"))
    checks.append(check("ffprobe", bool(ffprobe), ffprobe or "missing"))
    if "--full" in sys.argv:
        npx = shutil.which("npx.cmd") or shutil.which("npx")
        try:
            if not npx:
                raise FileNotFoundError("npx.cmd was not found on PATH")
            done = subprocess.run([npx, "--offline", "hyperframes@0.9.52", "--version"],
                                  cwd=ROOT, capture_output=True, text=True, timeout=30)
            ok = done.returncode == 0 and (done.stdout or "").strip()
            checks.append({"name": "hyperframes_offline", "status": "PASS" if ok else "PARTIAL",
                           "detail": {"command": [npx, "--offline", "hyperframes@0.9.52", "--version"],
                                      "output": (done.stdout or done.stderr).strip()[:300]}})
        except (OSError, subprocess.SubprocessError) as error:
            checks.append({"name": "hyperframes_offline", "status": "PARTIAL", "detail": str(error)[:300]})
    failed = [item["name"] for item in checks if item["status"] == "FAIL"]
    print(json.dumps({"status": "PASS" if not failed else "FAIL", "failed": failed, "checks": checks},
                     ensure_ascii=False, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
