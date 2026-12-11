#!/usr/bin/env python3
"""V2 -> internal voice worker proxy: browser-only safe surface.

The browser only ever talks to the V2 origin (default 8300).  This module
forwards the small, read-and-generate endpoint set that Voice Studio needs to
the locally bound internal worker recorded by tools/m5_voice_service.py.  It
never accepts a host/port from the request, never exposes arbitrary file
paths, and does not forward settings, dictionary, history, cleanup, open-folder
or library-mutation routes.  No destructive method is exposed.

C2-A: resolve state path via m5_voice_service.resolve_service_paths() (shared
PathManager contract). QA mode is fail-closed and does NOT proxy to production.
"""

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

import m5_voice_service

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFIX = "/v2/api/voice/"
TASK = r"[A-Za-z0-9_-]{1,48}"
MAX_BODY = 12_000_000
QA_PROXY_BLOCKED = "QA_VOICE_PROXY_BLOCKED_UNTIL_BACKEND_ISOLATION"

ALLOW = {
    "GET": [
        r"/tts/health$",
        r"/tts/voices$",
        r"/tts/model_status$",
        r"/tts/download_progress$",
        r"/tts/pause_config$",
        r"/narration/profiles$",
        rf"/tts/status/{TASK}$",
        r"/tts/download_file$",
    ],
    "POST": [
        r"/tts/preview$",
        r"/tts/generate$",
        r"/tts/generate-plan$",
        r"/narration/analyze$",
        r"/tts/regenerate_chunk$",
        r"/tts/merge$",
        r"/tts/srt/preview$",
        r"/tts/srt/export$",
        rf"/tts/resume/{TASK}$",
    ],
    "PATCH": [
        rf"/tts/tasks/{TASK}/segments/settings$",
    ],
}

DOWNLOAD_PATH = re.compile(
    rf"(?:{TASK}/(?:tts_task_manifest\.json|segments\.json|final\.wav|final\.mp3|final\.srt|chunk_\d+\.wav)|_preview/preview_\d+\.wav)$"
)
DOWNLOAD_FORMATS = {"", "srt", "wav", "mp3"}


def _resolved_paths(env=None):
    return m5_voice_service.resolve_service_paths(env=env)


def _port():
    paths = _resolved_paths()
    if paths["mode"] == "qa":
        raise m5_voice_service.VoiceServicePathError(QA_PROXY_BLOCKED)
    state = m5_voice_service.read_state(state_file=paths["state_file"])
    try:
        if state and state.get("root") == ROOT and state.get("voiceRoot") == os.path.join(ROOT, "modules", "voice"):
            return int(state["port"])
    except (ValueError, KeyError, TypeError):
        pass
    return int(os.environ.get("V2_VOICE_PORT", str(m5_voice_service.DEFAULT_PORT)))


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


def _download_query_error(query):
    """Return a short reason when a file request is not exactly path[/format]."""
    if not query:
        return "download_file requires path"
    if re.search(r"%(?:2f|5c|25)", query, re.IGNORECASE):
        return "encoded separators are not allowed"
    try:
        pairs = urllib.parse.parse_qsl(query, keep_blank_values=True, strict_parsing=True)
    except ValueError:
        return "invalid query string"
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        return "duplicate query parameter"
    if any(key not in ("path", "format") for key in keys):
        return "unexpected query parameter"
    values = dict(pairs)
    if "path" not in values:
        return "download_file requires path"
    value = values["path"]
    target_format = values.get("format", "")
    if not DOWNLOAD_PATH.fullmatch(value):
        return "unknown or unsafe download path"
    if target_format not in DOWNLOAD_FORMATS:
        return "unsupported download format"
    return None


def handle(handler, path, query, method):
    suffix = _safe_suffix("/" + path[len(PREFIX):])
    if suffix is None or not _allowed(method, suffix):
        return handler._tra(404, {"error": "voice API path not found"})
    if suffix == "/tts/download_file":
        problem = _download_query_error(query)
        if problem:
            return handler._tra(400, {"error": problem})
    try:
        paths = _resolved_paths()
    except m5_voice_service.VoiceServicePathError as error:
        return handler._tra(503, {"error": "voice service unavailable", "code": "INVALID_PATH_CONFIG", "detail": str(error)[:300]})
    if paths["mode"] == "qa":
        return handler._tra(503, {"error": "voice service unavailable", "code": QA_PROXY_BLOCKED,
                                  "detail": "QA mode does not proxy to production voice worker; backend data isolation not implemented"})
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
    try:
        port = _port()
    except m5_voice_service.VoiceServicePathError as error:
        return handler._tra(503, {"error": "voice service unavailable", "code": "INVALID_PATH_CONFIG", "detail": str(error)[:300]})
    url = f"http://127.0.0.1:{port}{suffix}"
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
