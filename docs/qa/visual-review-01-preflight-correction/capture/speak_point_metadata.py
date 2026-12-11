import hashlib
import json
import os
from datetime import datetime, timezone

ROOT = os.path.abspath("docs/qa/visual-review-01-preflight-correction")
SRC_ROOT = os.path.abspath("docs/qa/recovery-05-evidence-correction/screenshots")
DURATIONS = {"speak": 2.75, "point": 2.05}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


for action in ("speak", "point"):
    duration = DURATIONS[action]
    frames = []
    for progress in (0, 25, 50, 75, 100):
        name = f"{action}-seek-{progress:03d}-corrected.png"
        dst = os.path.join(ROOT, "evidence", action, name)
        src = os.path.join(SRC_ROOT, action, name)
        dst_hash = sha256(dst)
        src_hash = sha256(src)
        if dst_hash != src_hash:
            raise SystemExit(f"copy mismatch: {dst}")
        st = os.stat(dst)
        frames.append({
            "progress": progress / 100,
            "progress_label": f"{progress}%",
            "timeline_time_seconds": round(duration * progress / 100, 4),
            "timeline_duration_seconds": duration,
            "screenshot_path": f"evidence/{action}/{name}",
            "screenshot_sha256": dst_hash,
            "screenshot_size": [st.st_size],
            "source_path": f"docs/qa/recovery-05-evidence-correction/screenshots/{action}/{name}",
            "source_sha256": src_hash,
            "capture_timestamp": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(),
        })
    meta = {
        "schema_version": 1,
        "review_session": "VISUAL-REVIEW-01",
        "action_id": action,
        "evidence_source": "RECOVERY-05 corrected seek frames",
        "copied_without_modification": True,
        "duration_source": "runtime timeline duration recorded by RECOVERY-05",
        "timeline_duration_seconds": duration,
        "seek_method": "timeline progress (0/25/50/75/100%)",
        "frames": frames,
        "notes": "Originals under docs/qa/recovery-05-evidence-correction remain unchanged. Frame 000/100 are rest poses; 025/050/075 are intermediate seek samples, not a continuous video.",
    }
    out = os.path.join(ROOT, "evidence", action, f"{action}.metadata.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"wrote {out} ({len(frames)} frames, duration {duration}s)")
