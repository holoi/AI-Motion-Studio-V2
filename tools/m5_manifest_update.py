#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify preserved M0-M4 evidence and append/replace M5 evidence entries.

    python tools/m5_manifest_update.py

Existing non-M5 rows in evidence/MANIFEST.txt must match byte-for-byte hashes.
M5 rows are regenerated from the current files on disk; the script never
changes an older row.  Screenshots are copied from docs/qa/screenshots into
evidence/ with stable M5 names before hashing.
"""

import hashlib
import json
import os
import shutil
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE = os.path.join(ROOT, "evidence")
MANIFEST = os.path.join(EVIDENCE, "MANIFEST.txt")
REPORT = os.path.join(ROOT, "docs", "qa", "m5-manifest-verification.json")
M5_PREFIX = "m5-"

SCREENSHOTS = (
    ("docs/qa/screenshots/index.png", "m5-studio-home.png"),
    ("docs/qa/screenshots/projects.png", "m5-projects.png"),
    ("docs/qa/screenshots/script.png", "m5-script.png"),
    ("docs/qa/screenshots/voice.png", "m5-voice-studio.png"),
    ("docs/qa/screenshots/timeline.png", "m5-master-timeline.png"),
    ("docs/qa/screenshots/director.png", "m5-director-studio.png"),
    ("docs/qa/screenshots/render.png", "m5-render-manager.png"),
    ("docs/qa/screenshots/outputs.png", "m5-outputs.png"),
    ("docs/qa/screenshots/settings.png", "m5-settings-qa.png"),
)
GENERATED = (
    "m5-action-catalog.json",
    "m5-voice-preview.wav",
    "m5-voice-preview.srt",
    "m5-voice-manifest.json",
)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest().upper()


def read_rows(path):
    rows = []
    if not os.path.isfile(path):
        return rows
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if len(parts) == 3:
                rows.append({"name": parts[0], "bytes": int(parts[1]), "sha256": parts[2]})
    return rows


def row_for(name, base=None):
    path = os.path.join(base or EVIDENCE, name)
    if not os.path.isfile(path):
        return None
    return {"name": name, "bytes": os.path.getsize(path), "sha256": sha256(path)}


def main():
    old_rows = [row for row in read_rows(MANIFEST) if not row["name"].startswith(M5_PREFIX)]
    preserved, failures = [], []
    for row in old_rows:
        path = os.path.join(EVIDENCE, row["name"])
        ok = os.path.isfile(path) and os.path.getsize(path) == row["bytes"] and sha256(path) == row["sha256"]
        if not ok:
            failures.append(row["name"])
        preserved.append({"name": row["name"], "pass": bool(ok)})

    copied = []
    for source, target in SCREENSHOTS:
        src = os.path.join(ROOT, source)
        dst = os.path.join(EVIDENCE, target)
        if not os.path.isfile(src):
            failures.append(source)
            continue
        shutil.copyfile(src, dst)
        copied.append({"source": source, "target": target})

    m5_rows = []
    for name in [target for _, target in SCREENSHOTS] + list(GENERATED):
        row = row_for(name)
        if row is None:
            failures.append(name)
            continue
        m5_rows.append(row)

    if failures:
        report = {
            "status": "FAIL",
            "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "preservedEntries": len(old_rows),
            "failures": failures,
            "preserved": preserved,
            "copiedScreenshots": copied,
            "m5Entries": m5_rows,
        }
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(report, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        print(json.dumps(report["status"], ensure_ascii=False), failures)
        return 1

    lines = ["{}\t{}\t{}".format(row["name"], row["bytes"], row["sha256"])
             for row in old_rows + m5_rows]
    temporary = MANIFEST + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    os.replace(temporary, MANIFEST)

    report = {
        "status": "PASS",
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "preservedEntries": len(old_rows),
        "preserved": preserved,
        "copiedScreenshots": copied,
        "m5Entries": m5_rows,
        "totalEntries": len(old_rows) + len(m5_rows),
        "note": "M0-M4 rows were verified unchanged before appending/replacing M5 rows.",
    }
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(json.dumps({"status": "PASS", "preserved": len(old_rows), "m5": len(m5_rows),
                      "total": report["totalEntries"], "evidence": "docs/qa/m5-manifest-verification.json"},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
