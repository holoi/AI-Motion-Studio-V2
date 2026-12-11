import hashlib
import json
import os
import shutil
import zipfile
from datetime import datetime, timezone

CORRECTION = os.path.abspath("docs/qa/visual-review-01-preflight-correction")
PKG = os.path.join(CORRECTION, "package")
ZIP_PATH = os.path.join(CORRECTION, "VISUAL_REVIEW_01_CORRECTED.zip")
VERIFY_PATH = os.path.join(CORRECTION, "capture", "package-verification.json")
HTML = "VISUAL_REVIEW_CORRECTED.html"
TEMPLATE = "VISUAL_REVIEW_RESULTS_CORRECTED.template.json"
README = "README_REVIEW.md"
MANIFEST = "PACKAGE_MANIFEST.json"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def rel_workspace(path):
    return os.path.relpath(path, os.path.abspath(".")).replace("\\", "/")


def add_entry(entries, package_path, source_evidence, source_sha256, purpose):
    full = os.path.join(PKG, package_path)
    entries.append({
        "path": package_path.replace("\\", "/"),
        "size": os.path.getsize(full),
        "sha256": sha256(full),
        "source_evidence": source_evidence,
        "source_sha256": source_sha256,
        "location": "package",
        "purpose": purpose,
    })


if os.path.isdir(PKG):
    shutil.rmtree(PKG)
os.makedirs(PKG)

# root payload
shutil.copy2(os.path.join(CORRECTION, HTML), os.path.join(PKG, HTML))
shutil.copy2(os.path.join(CORRECTION, TEMPLATE), os.path.join(PKG, TEMPLATE))
shutil.copy2(os.path.join(CORRECTION, README), os.path.join(PKG, README))

# self-contained evidence
for dirpath, _, filenames in os.walk(os.path.join(CORRECTION, "evidence")):
    for name in sorted(filenames):
        src = os.path.join(dirpath, name)
        rel = os.path.relpath(src, CORRECTION)
        dst = os.path.join(PKG, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)

entries = []

old_html = os.path.abspath("docs/qa/visual-review-01/VISUAL_REVIEW.html")
add_entry(
    entries, HTML,
    "Created for VISUAL REVIEW 01 pre-flight correction; baseline layout from docs/qa/visual-review-01/VISUAL_REVIEW.html",
    sha256(old_html),
    "Corrected review console with 10 items, self-contained evidence, verdict validation, and JSON export.",
)
old_template = os.path.abspath("docs/qa/visual-review-01/VISUAL_REVIEW_RESULTS.template.json")
add_entry(
    entries, TEMPLATE,
    "Derived from docs/qa/visual-review-01/VISUAL_REVIEW_RESULTS.template.json with documented added fields",
    sha256(old_template),
    "Starting results JSON: 10 PENDING_USER items and schema additions.",
)
add_entry(
    entries, README,
    "Written for VISUAL REVIEW 01 pre-flight correction",
    None,
    "Review instructions, evidence scope, form semantics, and integrity notes.",
)

# Speak / Point copies
for action in ("speak", "point"):
    for n in (0, 25, 50, 75, 100):
        name = f"{action}-seek-{n:03d}-corrected.png"
        pkg_path = f"evidence/{action}/{name}"
        src = f"docs/qa/recovery-05-evidence-correction/screenshots/{action}/{name}"
        entries.append({
            "path": pkg_path,
            "size": os.path.getsize(os.path.join(PKG, pkg_path)),
            "sha256": sha256(os.path.join(PKG, pkg_path)),
            "source_evidence": src,
            "source_sha256": sha256(os.path.abspath(src)),
            "location": "package",
            "purpose": f"RECOVERY-05 corrected {action} seek frame {n}% (copied unchanged).",
        })
    meta = f"evidence/{action}/{action}.metadata.json"
    add_entry(
        entries, meta,
        "Generated from docs/qa/recovery-05-evidence-correction/screenshots by capture/speak_point_metadata.py",
        sha256(os.path.join(CORRECTION, "capture", "speak_point_metadata.py")),
        f"{action.capitalize()} per-frame progress/time/duration and source/package SHA-256.",
    )

# Expressions
expr_meta_path = os.path.join(CORRECTION, "evidence", "expressions", "expressions.metadata.json")
expr_meta = json.load(open(expr_meta_path, encoding="utf-8"))
expr_stdout = os.path.abspath("docs/qa/visual-review-01-preflight-correction/capture/expressions.stdout.txt")
for frame in expr_meta["frames"]:
    pkg_path = frame["screenshot_path"]
    add_entry(
        entries, pkg_path,
        f"Runtime SVG rasterized at 50% timeline; capture log {rel_workspace(expr_stdout)}",
        sha256(expr_stdout),
        f"{frame['id'].capitalize()} peak full-face evidence (512x512, no artwork change).",
    )
add_entry(
    entries, "evidence/expressions/expressions.metadata.json",
    "Generated from capture/expressions.stdout.txt runtime SVG frames and Scene Studio UI measurements",
    sha256(expr_stdout),
    "Expression durations, progress, viewBox, clipping limitation, and frame SHA-256.",
)
ui_full_pkg = "evidence/expressions/ui-crop-happy.png"
expr_steps = os.path.abspath("docs/qa/visual-review-01-preflight-correction/capture/expr-ui-crop.steps.json")
add_entry(
    entries, ui_full_pkg,
    f"Full-page Scene Studio capture produced with {rel_workspace(expr_steps)}",
    sha256(expr_steps),
    "Supplementary proof of the in-app expression preview lower-face crop.",
)
add_entry(
    entries, "evidence/expressions/ui-crop-happy-panel.png",
    "Cropped from package file evidence/expressions/ui-crop-happy.png (no retouching)",
    sha256(os.path.join(PKG, ui_full_pkg)),
    "Compact UI-limitation evidence used by the review console.",
)

# Builder / Library frames
for family in ("builder", "library"):
    for action in ("wave", "nod"):
        meta_name = f"{family}-{action}.metadata.json"
        meta_path = os.path.join(CORRECTION, "evidence", family, meta_name)
        meta = json.load(open(meta_path, encoding="utf-8"))
        for frame in meta["frames"]:
            pkg_path = frame["screenshot_path"]
            src_abs = os.path.join(CORRECTION, frame["source_full_screenshot_path"])
            src_rel = rel_workspace(src_abs)
            src_hash = sha256(src_abs)
            if src_hash != frame["source_full_sha256"]:
                raise SystemExit(f"source hash mismatch: {src_abs}")
            add_entry(
                entries, pkg_path,
                src_rel,
                src_hash,
                f"{family.capitalize()} {action} frame {frame['progress_label']} at exact timeline progress.",
            )
        capture_source = meta.get("capture_source", "")
        steps_path = os.path.join(CORRECTION, capture_source)
        stdout_path = os.path.join(CORRECTION, "capture", f"{family}-{action}.stdout.txt")
        add_entry(
            entries, f"evidence/{family}/{meta_name}",
            f"{rel_workspace(steps_path)}; stdout {rel_workspace(stdout_path)}",
            sha256(steps_path) if os.path.exists(steps_path) else None,
            f"{family.capitalize()} {action} metadata: action/timeline/duration/SHA-256 and pixel diffs.",
        )

# Ensure every package payload file is covered by manifest, except manifest itself
payload = []
for dirpath, _, filenames in os.walk(PKG):
    for name in filenames:
        rel = os.path.relpath(os.path.join(dirpath, name), PKG).replace("\\", "/")
        if rel != MANIFEST:
            payload.append(rel)
missing = sorted(set(payload) - {e["path"] for e in entries})
extra = sorted({e["path"] for e in entries} - set(payload))
if missing or extra:
    raise SystemExit(f"manifest mismatch missing={missing} extra={extra}")

entries.sort(key=lambda e: e["path"])
manifest = {
    "package": "VISUAL_REVIEW_01_CORRECTED.zip",
    "review_session": "VISUAL-REVIEW-01",
    "prepared_at": "2026-12-04",
    "package_built_at": datetime.now(timezone.utc).isoformat(),
    "workspace": "D:/AI-Motion-Studio-V2",
    "branch": "master",
    "git_head": "a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d",
    "self_contained": True,
    "external_images": False,
    "entry_count": len(entries),
    "manifest_note": "This manifest covers every package payload file except itself. Its own SHA-256 is recorded in capture/package-verification.json.",
    "entries": entries,
}
manifest_path = os.path.join(PKG, MANIFEST)
with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
    f.write("\n")

if os.path.exists(ZIP_PATH):
    os.remove(ZIP_PATH)
with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
    for rel in sorted(payload + [MANIFEST]):
        zf.write(os.path.join(PKG, rel), arcname=rel)

# Verify ZIP CRC and member hashes
with zipfile.ZipFile(ZIP_PATH) as zf:
    bad_crc = zf.testzip()
    if bad_crc is not None:
        raise SystemExit(f"ZIP CRC failure: {bad_crc}")
    members = {i.filename: i for i in zf.infolist()}
    verify_entries = []
    for rel in sorted(payload + [MANIFEST]):
        data = zf.read(rel)
        digest = hashlib.sha256(data).hexdigest()
        expected = sha256(os.path.join(PKG, rel))
        if digest != expected:
            raise SystemExit(f"ZIP member hash mismatch: {rel}")
        verify_entries.append({
            "path": rel,
            "size": len(data),
            "sha256": digest,
            "crc32": format(members[rel].CRC, "08x"),
            "manifest_match": rel == MANIFEST or next(e["sha256"] for e in entries if e["path"] == rel) == digest,
        })

verify = {
    "zip_path": rel_workspace(ZIP_PATH),
    "zip_size": os.path.getsize(ZIP_PATH),
    "zip_sha256": sha256(ZIP_PATH),
    "crc_test": "PASS",
    "manifest_path": MANIFEST,
    "manifest_sha256": sha256(manifest_path),
    "entry_count": len(payload),
    "entries": verify_entries,
    "all_manifest_hashes_match": all(e["manifest_match"] for e in verify_entries),
}
with open(VERIFY_PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(verify, f, ensure_ascii=False, indent=2)
    f.write("\n")

print(json.dumps({
    "zip": rel_workspace(ZIP_PATH),
    "zip_size": verify["zip_size"],
    "zip_sha256": verify["zip_sha256"],
    "entries": len(payload),
    "manifest_entries": len(entries),
    "crc": verify["crc_test"],
    "manifest_sha256": verify["manifest_sha256"],
}, ensure_ascii=False, indent=2))
