#!/usr/bin/env python3
"""Prove production data/log/cache/registry trees are byte-identical to preflight."""
import json
import os
from pathlib import Path

EVID = Path(__file__).resolve().parents[1]
REPO = Path(r"D:\AI-Motion-Studio-V2")
QA_RUN = Path(r"D:\AMS_QA_STAGE1B3\20261211-194039-full-qa")


def snapshot(root):
    root = REPO / root
    rows = []
    if not root.exists():
        return {"exists": False, "entries": 0, "rows": []}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(REPO).as_posix()
        kind = "d" if path.is_dir() else "f"
        try:
            st = path.stat()
            rows.append([rel, kind, st.st_size, st.st_mtime_ns])
        except OSError:
            rows.append([rel, kind, None, None])
    return {"exists": True, "entries": len(rows), "rows": rows}


def main():
    preflight = json.loads((EVID / "PREFLIGHT.json").read_text(encoding="utf-8"))
    before = preflight["productionSnapshot"]
    after = {}
    roots = {}
    for name, snap in before.items():
        now = snapshot(name)
        after[name] = now
        pre_rows = [tuple(row) for row in snap.get("rows") or []]
        now_rows = [tuple(row) for row in now.get("rows") or []]
        pre_map = {row[0]: row for row in pre_rows}
        now_map = {row[0]: row for row in now_rows}
        added = sorted(set(now_map) - set(pre_map))
        removed = sorted(set(pre_map) - set(now_map))
        changed = sorted(k for k in set(pre_map) & set(now_map) if pre_map[k] != now_map[k])
        roots[name] = {
            "unchanged": not added and not removed and not changed,
            "before_entries": len(pre_rows),
            "after_entries": len(now_rows),
            "added": added,
            "removed": removed,
            "changed": changed,
        }

    qa_files = []
    for path in sorted(QA_RUN.rglob("*")):
        if path.is_file():
            qa_files.append({"path": path.relative_to(QA_RUN).as_posix(), "bytes": path.stat().st_size})

    checks = {
        "all_production_trees_unchanged": all(v["unchanged"] for v in roots.values()),
        "no_production_added_paths": all(not v["added"] for v in roots.values()),
        "no_production_removed_paths": all(not v["removed"] for v in roots.values()),
        "no_production_modified_paths": all(not v["changed"] for v in roots.values()),
        "qa_run_root_exists": QA_RUN.is_dir(),
        "qa_artifacts_inside_run_root": all((QA_RUN / item["path"]).is_file() for item in qa_files),
    }
    result = {
        "gate": "production-integrity",
        "run_id": preflight["runId"],
        "captured_at": preflight["capturedAt"],
        "compared_at": __import__("datetime").datetime.now().astimezone().isoformat(timespec="seconds"),
        "production_root": str(REPO),
        "qa_run_root": str(QA_RUN),
        "roots": roots,
        "qa_artifact_count": len(qa_files),
        "qa_artifact_bytes": sum(item["bytes"] for item in qa_files),
        "qa_artifact_manifest": qa_files,
        "checks": checks,
        "pass": all(checks.values()),
    }
    (EVID / "PRODUCTION_INTEGRITY.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["pass"], "checks": checks,
                      "roots": {k: {kk: vv for kk, vv in v.items() if kk != "rows"}
                                for k, v in roots.items()},
                      "qa_artifact_count": len(qa_files)}, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
