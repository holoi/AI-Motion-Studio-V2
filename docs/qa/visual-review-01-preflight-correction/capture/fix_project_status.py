from pathlib import Path

p = Path("docs/PROJECT_STATUS.md")
raw = p.read_bytes()
if raw[:3] == b"\xef\xbb\xbf":
    raise SystemExit("unexpected BOM")
text = raw.decode("utf-8")

replacements = [
    ("**Root cause**: 2/shared.js", "**Root cause**: v2/shared.js"),
    ("eutral không có trong", "Neutral không có trong"),
    ("ig-svg.js EXPRESSIONS", "rig-svg.js EXPRESSIONS"),
    ("trong 2/scene.html", "trong v2/scene.html"),
    ("udit-7.steps.json", "audit-7.steps.json"),
    ("RECOVERY-04 ? EVIDENCE", "RECOVERY-04 — EVIDENCE"),
    ("| H?ng m?c |", "| Hạng mục |"),
    ("| K?t lu?n |", "| Kết luận |"),
]
for old, new in replacements:
    if text.count(old) != 1:
        raise SystemExit(f"expected exactly one occurrence: {old!r} -> {text.count(old)}")
    text = text.replace(old, new)

p.write_bytes(text.encode("utf-8"))
print("bytes", len(text.encode("utf-8")))
for needle in ["2/shared.js", "ig-svg.js", "udit-7.steps.json", "H?ng m?c", "K?t lu?n", "RECOVERY-04 ?"]:
    print(needle, text.count(needle))
for i, line in enumerate(text.splitlines(), 1):
    if i in (63, 77, 78, 79, 80, 83, 85):
        print(i, repr(line))
