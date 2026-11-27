#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify M5.1 final documents against real evidence paths, hashes and statuses.

    python tools/m5_1_verify_docs.py

This is a documentation integrity check, not visual or user acceptance.
"""

import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERIFICATION = "docs/qa/milestone-5-1-verification.json"
FINAL_REPORT = "docs/MILESTONE_5_1_FINAL_REPORT.md"
AUDIT = "docs/M5_FEATURE_COMPLETION_AUDIT.md"
GUIDE = "docs/M5_1_USER_GUIDE.md"

EXPECTED_STATUSES = {
    "VISUAL_REVIEW_STATUS": "PARTIAL",
    "USER_ACCEPTANCE_STATUS": "PARTIAL",
    "HOST_NETWORK_ISOLATION_STATUS": "PARTIAL",
    "REGRESSION_STATUS": "PARTIAL",
    "CHECK_SCENE_STATUS": "PARTIAL",
    "ACTION_VISUAL_QUALIFICATION_STATUS": "PARTIAL",
    "CHATGPT_WEB_PILOT_STATUS": "USER_INPUT_REQUIRED",
    "REAL_SHORT_VIDEO_STATUS": "USER_INPUT_REQUIRED",
    "REAL_LONG_VIDEO_STATUS": "BLOCKED_ON_SHORT_ACCEPTANCE",
    "MILESTONE_6_STATUS": "OUT_OF_SCOPE",
}

FORBIDDEN_PROMOTIONS = (
    "VISUAL_REVIEW_STATUS=PASS",
    "USER_ACCEPTANCE_STATUS=PASS",
    "CHATGPT_WEB_PILOT_STATUS=PASS",
    "REAL_SHORT_VIDEO_STATUS=PASS",
    "REAL_LONG_VIDEO_STATUS=PASS",
    "MILESTONE_6_STATUS=PASS",
    "V3_STATUS=PASS",
)


def path(relative):
    return os.path.join(ROOT, *relative.split("/"))


def raw(relative):
    with open(path(relative), "rb") as handle:
        return handle.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def collect_sha256(value, result=None):
    if result is None:
        result = set()
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "sha256" and isinstance(item, str) and re.fullmatch(r"[0-9a-f]{64}", item):
                result.add(item)
            collect_sha256(item, result)
    elif isinstance(value, list):
        for item in value:
            collect_sha256(item, result)
    return result


def main():
    failures = []
    report = json.loads(raw(VERIFICATION).decode("utf-8"))
    statuses = report.get("statuses") or {}

    def check(name, ok, detail=""):
        if not ok:
            failures.append({"check": name, "detail": detail})

    for key, expected in EXPECTED_STATUSES.items():
        check("status:" + key, statuses.get(key) == expected,
              {"expected": expected, "actual": statuses.get(key)})

    indexed = []
    for section in ("evidence",):
        for item in report.get(section) or []:
            indexed.append(item)
    for item in report.get("pilot", {}).get("files") or []:
        indexed.append(item)
    reel = report.get("actionReview", {}).get("verificationReel")
    if reel:
        indexed.append(reel)
    seen = set()
    for item in indexed:
        relative = item.get("path")
        if not relative or relative in seen:
            continue
        seen.add(relative)
        if not os.path.isfile(path(relative)):
            check("file:" + relative, False, "missing")
            continue
        data = raw(relative)
        check("bytes:" + relative, item.get("bytes") in (None, len(data)),
              {"expected": item.get("bytes"), "actual": len(data)})
        check("sha256:" + relative, item.get("sha256") in (None, sha256_bytes(data)),
              {"expected": item.get("sha256"), "actual": sha256_bytes(data)})

    script = raw("v2/projects/p877be90ae19/script/current.txt")
    check("pilot:scriptSha256", sha256_bytes(script) == report["pilot"]["scriptSha256"],
          {"expected": report["pilot"]["scriptSha256"], "actual": sha256_bytes(script)})
    check("pilot:scriptCharacters", len(script.decode("utf-8")) == report["pilot"]["scriptCharacters"],
          {"expected": report["pilot"]["scriptCharacters"], "actual": len(script.decode("utf-8"))})

    context = json.loads(raw("evidence/m5-1/m5-1-pilot-context.json").decode("utf-8"))
    check("context:contextVersion", context.get("contextVersion") == "m4-context/1", context.get("contextVersion"))
    check("context:contextRevision", context.get("contextRevision") == report["pilot"]["contextRevision"],
          context.get("contextRevision"))
    timing = ((context.get("narration") or {}).get("timingPolicy") or {})
    check("context:timingAuthority", timing.get("authoritativeFields") == [
        "chunks[*].actual_start", "chunks[*].actual_end"], timing)
    check("context:estimatedUnused", timing.get("estimatedFieldsUsed") is False, timing)

    manifest = json.loads(raw("evidence/m5-1/m5-1-pilot-tts-task-manifest.json").decode("utf-8"))
    chunks = manifest.get("chunks") or []
    check("manifest:10Chunks", len(chunks) == 10, len(chunks))
    check("manifest:allActualTimed", all(
        isinstance(chunk.get("actual_start"), (int, float)) and
        isinstance(chunk.get("actual_end"), (int, float)) for chunk in chunks), "actual_start/actual_end missing")

    texts = {FINAL_REPORT: raw(FINAL_REPORT).decode("utf-8"),
             AUDIT: raw(AUDIT).decode("utf-8")}
    for relative, text in texts.items():
        for key, expected in EXPECTED_STATUSES.items():
            check(f"doc:{relative}:{key}", f"{key}={expected}" in text)
        for forbidden in FORBIDDEN_PROMOTIONS:
            check(f"doc:{relative}:no-{forbidden}", forbidden not in text)
    for relative in (GUIDE,):
        check("file:" + relative, os.path.isfile(path(relative)))

    known_hashes = collect_sha256(report)
    known_hashes.add(sha256_bytes(script))
    known_hashes.add(report["pilot"]["scriptSha256"])
    for found in set(re.findall(r"\b[0-9a-f]{64}\b", texts[FINAL_REPORT])):
        check("report:hash:" + found[:12], found in known_hashes, "hash not present in verification evidence")

    result = {
        "status": "PASS" if not failures else "FAIL",
        "checkedFiles": len(seen) + 3,
        "checkedStatuses": len(EXPECTED_STATUSES),
        "failures": failures,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
