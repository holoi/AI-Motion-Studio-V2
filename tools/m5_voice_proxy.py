#!/usr/bin/env python3
"""V2 -> internal voice worker proxy.

The browser only ever talks to the V2 origin (default 8300).  This module
forwards a strict allowlist of voice API paths to the locally bound internal
worker recorded by tools/m5_voice_service.py.  It never accepts a host/port
from the request and never exposes arbitrary file paths.
"""

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "run", "voice-service.json")
PREFIX = "/v2/api/voice/"
TASK = r"[A-Za-z0-9_-]{1,48}"
MAX_BODY = 12_000_000

ALLOW = {
    "GET": [
        r"/tts/health$", r"/tts/voices$", r"/tts/model_status$", r"/tts/settings$",
        r"/tts/resource_catalog$", r"/tts/download_progress$", r"/tts/pause_config$",
        r"/tts/history$", r"/tts/library$", r"/tts/dict/acronyms$", r"/tts/dict/words$",
        r"/narration/profiles$",
        rf"/tts/status/{TASK}$", rf"/tts/download_file$",
    ],
    "POST": [
        r"/tts/preview$", r"/tts/generate$", r"/tts/generate-plan$", r"/narration/analyze$",
        r"/tts/regenerate_chunk$", r"/tts/merge$", r"/tts/srt/preview$", r"/tts/srt/export$",
        r"/tts/settings$", r"/tts/pause_config$", r"/tts/library/cleanup$",
        r"/tts/dict/acronyms$", r"/tts/dict/words$",
        rf"/tts/resume/{TASK}$", rf"/tts/reset/{TASK}$",
        rf"/tts/library/{TASK}/trash$", rf"/tts/library/{TASK}/restore$",
        rf"/tts/library/{TASK}/open-folder$",
    ],
    "PATCH": [
        rf"/tts/tasks/{TASK}/segments/settings$", rf"/tts/library/{TASK}/name$",
    ],
    "DELETE": [
        r"/tts/history$", r"/tts/dict/acronyms$", r"/tts/dict/words$", rf"/tts/history/{TASK}$",
        rf"/tts/library/{TASK}/permanent$",
    ],
}


def _port():
    try:
        with open(STATE, encoding="utf-8") as handle:
            state = json.load(handle)
        if state.get("root") == ROOT and state.get("voiceRoot") == os.path.join(ROOT, "modules", "voice"):
            return int(state["port"])
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return int(os.environ.get("V2_VOICE_PORT", "8130"))


def _safe_suffix(suffix):
    decoded = suffix
    for _ in range(3):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    if "\\" in decoded or ".." in re.split(r"[/?&]+", decoded):
        return None
    if re.search(r"[\x00-\x1f\x7f]", decoded):
        return None
    return decoded


def _allowed(method, suffix):
    return any(re.match(pattern, suffix) for pattern in ALLOW.get(method, []))


def handle(handler, path, query, method):
    suffix = _safe_suffix("/" + path[len(PREFIX):])
    if suffix is None or not _allowed(method, suffix):
        return handler._tra(404, {"error": "voice API path not found"})
    body = b""
    content_type = "application/json; charset=utf-8"
    if method in ("POST", "PATCH"):
        try:
            length = int(handler.headers.get("Content-Length") or 0)
        except ValueError:
            return handler._tra(400, {"error": "invalid content length"})
        if length > MAX_BODY:
            return handler._tra(413, {"error": "payload too large"})
        body = handler.rfile.read(length) if length else b""
        if body:
            try:
                json.loads(body.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                return handler._tra(400, {"error": "JSON body required"})
        content_type = handler.headers.get("Content-Type") or content_type
    url = f"http://127.0.0.1:{_port()}{suffix}"
    if query:
        url += "?" + query
    request = urllib.request.Request(url, data=body if body else None, method=method,
                                     headers={"Content-Type": content_type, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            raw = response.read()
            status = response.status
            media = response.headers.get("Content-Type") or "application/json; charset=utf-8"
            disposition = response.headers.get("Content-Disposition")
    except urllib.error.HTTPError as error:
        raw = error.read()
        status = error.code
        media = error.headers.get("Content-Type") or "application/json; charset=utf-8"
        disposition = None
    except (urllib.error.URLError, OSError) as error:
        return handler._tra(503, {"error": "voice service unavailable", "detail": str(error)[:300]})
    handler.send_response(status)
    handler.send_header("Content-Type", media)
    if disposition:
        handler.send_header("Content-Disposition", disposition)
    handler.send_header("Content-Length", str(len(raw)))
    handler.end_headers()
    handler.wfile.write(raw)
