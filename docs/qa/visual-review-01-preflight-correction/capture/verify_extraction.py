import hashlib
import json
import os
import tempfile
import zipfile

base = os.path.abspath("docs/qa/visual-review-01-preflight-correction")
zip_path = os.path.join(base, "VISUAL_REVIEW_01_CORRECTED.zip")
manifest_path = os.path.join(base, "package", "PACKAGE_MANIFEST.json")
manifest = json.load(open(manifest_path, encoding="utf-8"))
dest = tempfile.mkdtemp(prefix="ai-motion-vr01-corrected-")
with zipfile.ZipFile(zip_path) as zf:
    zf.extractall(dest)
    names = sorted(zf.namelist())
    bad = []
    for n in names:
        p = os.path.join(dest, n.replace("/", os.sep))
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if n == "PACKAGE_MANIFEST.json":
            expected = hashlib.sha256(open(manifest_path, "rb").read()).hexdigest()
        else:
            expected = next(e["sha256"] for e in manifest["entries"] if e["path"] == n)
        if h != expected:
            bad.append(n)
    html = os.path.join(dest, "VISUAL_REVIEW_CORRECTED.html")
    result = {
        "extracted_to": dest,
        "zip_members": len(names),
        "manifest_entries": len(manifest["entries"]),
        "manifest_present": os.path.exists(os.path.join(dest, "PACKAGE_MANIFEST.json")),
        "hash_mismatches": bad,
        "all_hashes_match": not bad,
        "html_exists": os.path.exists(html),
        "file_url": "file:///" + html.replace(os.sep, "/"),
        "files": names,
    }
    with open(os.path.join(base, "capture", "package-extraction-verification.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({k: result[k] for k in [
        "extracted_to", "zip_members", "manifest_entries", "manifest_present",
        "hash_mismatches", "all_hashes_match", "html_exists", "file_url"
    ]}, ensure_ascii=False, indent=2))
