"""Conservative Vietnamese narration planning.

The module does not claim to add emotion to a model without emotional
conditioning. It creates semantic segments and maps a narration style to safe
speed/pause values supported by the existing engine. Input words and
punctuation are never rewritten.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable


STYLE_PRESETS = {
    "tu_nhien": {"label": "Tự nhiên", "speed": 1.00, "pause": 0.38},
    "tram_am": {"label": "Trầm ấm", "speed": 0.94, "pause": 0.48},
    "suy_ngam": {"label": "Suy ngẫm", "speed": 0.90, "pause": 0.58},
    "truyen_cam": {"label": "Truyền cảm", "speed": 0.96, "pause": 0.48},
    "buon_nhe": {"label": "Buồn nhẹ", "speed": 0.89, "pause": 0.62},
    "bi_an": {"label": "Bí ẩn", "speed": 0.91, "pause": 0.56},
    "nhan_manh": {"label": "Nhấn mạnh", "speed": 0.97, "pause": 0.50},
    "cham_rai": {"label": "Kể chuyện chậm rãi", "speed": 0.86, "pause": 0.68},
}

_BOUNDARY_RE = re.compile(r"(?<=[.!?…])(?=(?:[\"'”’)]*)\s+|$)|\n+")
_CLAUSE_RE = re.compile(r"(?<=[,;:])(?=\s+)")
_QUESTION_HINTS = ("tại sao", "vì sao", "phải chăng", "liệu rằng", "bao giờ", "có bao giờ", "điều gì", "ai ", "ở đâu", "thế nào", "hay không")
_REFLECTIVE_HINTS = ("cuộc đời", "nhân sinh", "bình an", "hạnh phúc", "suy ngẫm", "thời gian", "lòng người", "phúc đức", "số phận", "ý nghĩa", "trưởng thành")
_SAD_HINTS = ("mất", "đau", "buồn", "cô đơn", "chia ly", "nước mắt", "hối tiếc")
_MYSTERY_HINTS = ("bí mật", "kỳ lạ", "đằng sau", "không ai biết", "bất ngờ")
_EMPHASIS_HINTS = ("hãy nhớ", "đừng quên", "quan trọng", "chính là", "thật ra", "nhất định")


@dataclass(frozen=True)
class _Unit:
    text: str
    start: int
    end: int


MAX_PLAN_CHARACTERS = 50_000
MAX_PLAN_SEGMENTS = 300
MAX_SEGMENT_CHARACTERS = 1_000


def _non_space(text: str) -> str:
    return re.sub(r"\s+", "", text)


def _units(text: str) -> list[_Unit]:
    if not text:
        return []
    points = [0]
    for match in _BOUNDARY_RE.finditer(text):
        points.append(match.end())
    points.append(len(text))
    result: list[_Unit] = []
    for a, b in zip(points, points[1:]):
        if a == b:
            continue
        raw = text[a:b]
        if raw.strip():
            result.append(_Unit(raw, a, b))
        elif result:
            prev = result[-1]
            result[-1] = _Unit(prev.text + raw, prev.start, b)
    return result


def _split_long(unit: _Unit, max_chars: int) -> list[_Unit]:
    if len(unit.text.strip()) <= max_chars:
        return [unit]
    result: list[_Unit] = []
    cursor = unit.start
    pieces = _CLAUSE_RE.split(unit.text)
    buf = ""
    for piece in pieces:
        candidate = buf + piece
        if buf and len(candidate.strip()) > max_chars:
            result.append(_Unit(buf, cursor, cursor + len(buf)))
            cursor += len(buf)
            buf = piece
        else:
            buf = candidate
    if buf:
        result.append(_Unit(buf, cursor, cursor + len(buf)))
    final: list[_Unit] = []
    for item in result or [unit]:
        if len(item.text.strip()) <= max_chars:
            final.append(item)
            continue
        local = item.start
        current = ""
        current_start = local
        for match in re.finditer(r"\S+(?:\s+|$)", item.text):
            word = match.group(0)
            if current and len((current + word).strip()) > max_chars:
                final.append(_Unit(current, current_start, current_start + len(current)))
                current_start += len(current)
                current = word
            else:
                current += word
        if current:
            final.append(_Unit(current, current_start, current_start + len(current)))
    return final


def _merge_short(units: Iterable[_Unit], min_chars: int, target_chars: int) -> list[_Unit]:
    merged: list[_Unit] = []
    for unit in units:
        visible = len(unit.text.strip())
        if merged and (visible < min_chars or len(merged[-1].text.strip()) < min_chars):
            prev = merged[-1]
            if len((prev.text + unit.text).strip()) <= target_chars:
                merged[-1] = _Unit(prev.text + unit.text, prev.start, unit.end)
                continue
        merged.append(unit)
    if len(merged) > 1 and len(merged[-1].text.strip()) < min_chars:
        prev, last = merged[-2], merged[-1]
        if len((prev.text + last.text).strip()) <= target_chars:
            merged[-2:] = [_Unit(prev.text + last.text, prev.start, last.end)]
    return merged


def _fit_segment_limit(units: list[_Unit], max_segments: int, max_chars: int) -> list[_Unit]:
    """Merge the smallest adjacent units without changing a single character."""
    result = list(units)
    while len(result) > max_segments:
        choices = [
            (len(result[i].text) + len(result[i + 1].text), i)
            for i in range(len(result) - 1)
            if len(result[i].text + result[i + 1].text) <= max_chars
        ]
        if not choices:
            raise ValueError(
                f"Timeline vuot {max_segments} segment va khong the gop an toan; "
                "hay chia kich ban thanh nhieu phan."
            )
        _, index = min(choices)
        left, right = result[index], result[index + 1]
        result[index:index + 2] = [_Unit(left.text + right.text, left.start, right.end)]
    return result


def _emotion(text: str, default_style: str) -> tuple[str, list[str]]:
    low = text.lower()
    if "?" in text or any(h in low for h in _QUESTION_HINTS):
        return "suy_ngam", ["câu hỏi tu từ", "lên giọng nhẹ ở cuối câu"]
    if any(h in low for h in _EMPHASIS_HINTS) or "!" in text:
        return "nhan_manh", ["ý chính", "nhấn từ khóa, không tăng âm lượng quá mức"]
    if any(h in low for h in _SAD_HINTS):
        return "buon_nhe", ["sắc thái buồn", "hạ nhịp và nghỉ dài hơn"]
    if any(h in low for h in _MYSTERY_HINTS):
        return "bi_an", ["gợi mở", "ngắt trước thông tin quan trọng"]
    if any(h in low for h in _REFLECTIVE_HINTS):
        return "suy_ngam", ["suy ngẫm", "đọc chậm và hạ giọng cuối câu"]
    return default_style, ["giữ nhịp tự nhiên"]


def _estimated_seconds(text: str, speed: float, pause: float) -> float:
    words = len(re.findall(r"\w+", text, flags=re.UNICODE))
    speech = max(0.7, words / max(1.6, 2.55 * speed))
    return round(speech + pause, 3)


def analyze_script(text: str, style: str = "suy_ngam", voice_id: str = "minhquang", min_chars: int = 24, target_chars: int = 155, max_chars: int = 260) -> dict:
    if style not in STYLE_PRESETS:
        raise ValueError(f"Phong cách không hợp lệ: {style}")
    source = text or ""
    if len(source) > MAX_PLAN_CHARACTERS:
        raise ValueError(
            f"Script has {len(source)} characters, exceeding the {MAX_PLAN_CHARACTERS}-character plan limit; "
            "split it into multiple parts."
        )
    if not source.strip():
        raise ValueError("Kịch bản trống")
    if min_chars < 1 or not (min_chars <= target_chars <= max_chars):
        raise ValueError("Giới hạn phân đoạn không hợp lệ")
    split: list[_Unit] = []
    for unit in _units(source):
        split.extend(_split_long(unit, max_chars))
    units = _fit_segment_limit(
        _merge_short(split, min_chars, target_chars),
        MAX_PLAN_SEGMENTS,
        MAX_SEGMENT_CHARACTERS,
    )
    timeline = 0.0
    segments = []
    for index, unit in enumerate(units):
        emotion, cues = _emotion(unit.text, style)
        preset = STYLE_PRESETS[emotion]
        speed = float(preset["speed"])
        pause = float(preset["pause"])
        if unit.text.rstrip().endswith("?"):
            pause += 0.10
        elif unit.text.rstrip().endswith(("!", "…")):
            pause += 0.12
        duration = _estimated_seconds(unit.text, speed, pause)
        segments.append({"index": index, "text": unit.text, "voice_id": voice_id, "emotion": emotion, "emotion_label": STYLE_PRESETS[emotion]["label"], "speed": speed, "pause_after": round(pause, 2), "cues": cues, "estimated_start": round(timeline, 3), "estimated_end": round(timeline + duration, 3), "estimated_duration": duration, "source_start": unit.start, "source_end": unit.end, "status": "pending"})
        timeline += duration
    validation = validate_timeline(source, segments)
    return {"style": style, "voice_id": voice_id, "segments": segments, "estimated_duration": round(timeline, 3), "validation": validation, "engine_limit": "Piper không có điều khiển emotion/prosody trực tiếp; phong cách được áp dụng bằng phân đoạn, tốc độ an toàn và khoảng nghỉ."}


def validate_timeline(source: str, segments: list[dict]) -> dict:
    reconstructed = "".join(str(s.get("text", "")) for s in segments)
    content_preserved = source == reconstructed
    order_valid = all(int(s.get("index", -1)) == i for i, s in enumerate(segments))
    non_empty = all(str(s.get("text", "")).strip() for s in segments)
    return {"content_preserved": content_preserved, "order_valid": order_valid, "non_empty": non_empty, "valid": content_preserved and order_valid and non_empty, "source_non_space_chars": len(_non_space(source)), "timeline_non_space_chars": len(_non_space(reconstructed))}
