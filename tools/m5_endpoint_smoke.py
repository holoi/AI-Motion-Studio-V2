#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5 endpoint smoke test against a running V2 server.

    python tools/m5_endpoint_smoke.py --base http://127.0.0.1:8301

Checks the M5 system/catalog/status endpoints, the V2 voice proxy, the
project outputs endpoint, and every unified UI page.  It creates one temporary
project and removes it before writing evidence.  No external network access,
no browser, no visual or user approval claim.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_EVIDENCE = os.path.join(ROOT, "docs", "qa", "m5-endpoints-smoke.json")
PAGES = (
    "/v2/",
    "/v2/projects.html",
    "/v2/script.html",
    "/v2/voice.html",
    "/v2/timeline.html",
    "/v2/director.html",
    "/v2/render.html",
    "/v2/outputs.html",
    "/v2/settings.html",
)


def call(base, method, path, payload=None, timeout=60):
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    request = urllib.request.Request(base + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
            return response.status, raw, dict(response.headers)
    except urllib.error.HTTPError as error:
        return error.code, error.read(), dict(error.headers)


def as_json(status, raw, headers=None):
    try:
        return status, json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return status, {"decodeError": raw[:200].decode("utf-8", "replace")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8301")
    parser.add_argument("--evidence", default=DEFAULT_EVIDENCE)
    args = parser.parse_args()
    base = args.base.rstrip("/")

    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "pass": bool(ok), "detail": str(detail)[:400]})
        print(("PASS" if ok else "FAIL"), name, str(detail)[:220])

    status, payload = as_json(*call(base, "GET", "/v2/api/system/preflight"))
    check("system preflight endpoint",
          status == 200 and payload.get("status") == "PASS" and not payload.get("failed"),
          payload.get("failed") or payload.get("status"))

    status, payload = as_json(*call(base, "GET", "/v2/api/catalog/qualification"))
    counts = (payload.get("counts") or {}).get("primaryQualification") or {}
    check("catalog qualification endpoint",
          status == 200 and payload.get("status") == "ok"
          and len(payload.get("actions", [])) == 243
          and counts.get("visual-approved") == 0,
          {"actions": len(payload.get("actions", [])), "counts": counts})

    status, payload = as_json(*call(base, "GET", "/v2/api/system/status"))
    statuses = payload.get("statuses") or {}
    check("honest status endpoint",
          status == 200 and payload.get("overallStatus") == "PARTIAL"
          and statuses.get("USER_ACCEPTANCE_STATUS") == "PARTIAL"
          and statuses.get("VISUAL_REVIEW_STATUS") == "PARTIAL",
          {"overall": payload.get("overallStatus"),
           "visual": statuses.get("VISUAL_REVIEW_STATUS"),
           "user": statuses.get("USER_ACCEPTANCE_STATUS")})

    for page in PAGES:
        status, raw, headers = call(base, "GET", page)
        check("static " + page,
              status == 200 and len(raw) > 500 and b"<html" in raw[:400].lower(),
              {"status": status, "bytes": len(raw)})

    status, payload = as_json(*call(base, "GET", "/v2/api/voice/tts/health"))
    check("voice health via V2 proxy",
          status == 200 and payload.get("ready") is True
          and all(item.get("ready") for item in (payload.get("voices") or {}).values()),
          {"status": status, "ready": payload.get("ready"),
           "voices": list((payload.get("voices") or {}).keys())})

    status, payload = as_json(*call(base, "GET", "/v2/api/voice/narration/profiles"))
    check("voice narration profiles via V2 proxy",
          status == 200 and isinstance(payload.get("styles"), dict)
          and isinstance(payload.get("voices"), dict),
          list((payload.get("styles") or {}).keys())[:5])

    text = "Một câu chuyện ngắn để kiểm tra nhịp đọc trong Voice Studio."
    status, payload = as_json(*call(base, "POST", "/v2/api/voice/narration/analyze",
                                    {"text": text, "style": "suy_ngam", "voice_id": "minhquang"}))
    check("voice analyze via V2 proxy",
          status == 200 and isinstance(payload.get("segments"), list)
          and bool(payload.get("estimated_duration")),
          payload.get("estimated_duration"))
    segments = payload.get("segments") or [] if status == 200 else []
    if segments:
        cues = [{"index": index + 1, "start": segment.get("estimated_start", 0),
                 "end": segment.get("estimated_end", 0.5), "text": segment.get("text", "")}
                for index, segment in enumerate(segments)]
        status, srt = as_json(*call(base, "POST", "/v2/api/voice/tts/srt/preview",
                                    {"segments": cues, "timing": "estimated"}))
        check("voice estimated SRT preview via V2 proxy",
              status == 200 and "content" in srt,
              {"status": status, "cues": len(cues)})

    status, payload = as_json(*call(base, "GET", "/api/v2/health"))
    check("M2 health unchanged",
          status == 200 and payload.get("status") == "ok", payload)

    project_id = None
    try:
        status, payload = as_json(*call(base, "POST", "/v2/api/projects",
                                        {"name": "M5 endpoint smoke", "script": "Kiểm tra outputs."}))
        project_id = (payload.get("project") or {}).get("id")
        check("temporary project create", status == 201 and bool(project_id), project_id)
        if project_id:
            status, payload = as_json(*call(base, "GET",
                                            "/v2/api/projects/" + project_id + "/outputs"))
            check("project outputs endpoint",
                  status == 200 and isinstance(payload.get("outputs"), list),
                  {"status": status, "outputs": payload.get("outputs")})
    finally:
        if project_id:
            status, payload = as_json(*call(base, "DELETE",
                                            "/v2/api/projects/" + project_id + "?confirm=1"))
            check("temporary project cleanup", status == 200, {"status": status})

    failed = [item["name"] for item in checks if not item["pass"]]
    report = {
        "status": "PASS" if not failed else "FAIL",
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "baseUrl": base,
        "scope": "M5 system/catalog/status endpoints, voice proxy, project outputs, unified UI pages",
        "assertion": "Endpoints must return live data and must not promote visual or user acceptance.",
        "checks": checks,
        "assertions": len(checks),
        "failed": failed,
    }
    os.makedirs(os.path.dirname(args.evidence), exist_ok=True)
    temporary = args.evidence + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.replace(temporary, args.evidence)
    print(json.dumps({"status": report["status"], "assertions": len(checks),
                      "failed": failed, "evidence": os.path.relpath(args.evidence, ROOT).replace("\\", "/")},
                     ensure_ascii=False))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
