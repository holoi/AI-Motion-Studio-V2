"""SRT generation that never mutates narration text.

Timing is segment-level.  Splitting a long segment into smaller subtitle cues
distributes its known/estimated duration proportionally; it is deliberately
labelled as estimated because Piper does not expose word alignment.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SubtitleResult:
    content: str
    cue_count: int
    duration: float
    timing: str


def _timestamp(seconds: float) -> str:
    milliseconds = max(0, round(seconds * 1000))
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    secs, milliseconds = divmod(milliseconds, 1_000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def _estimated_speech_seconds(text: str, speed: float) -> float:
    words = len(re.findall(r"\S+", text))
    # Vietnamese narration is normally about 2.55 words/second at 1.0x.
    return max(0.7, words / max(1.6, 2.55 * max(0.8, min(1.2, speed))))


def _split_text(text: str, max_line_chars: int, max_lines: int) -> list[str]:
    limit = max(16, min(80, max_line_chars)) * max(1, min(2, max_lines))
    if len(text) <= limit:
        return [text]
    pieces: list[str] = []
    remaining = text
    while len(remaining) > limit:
        cut = max(remaining.rfind(mark, 0, limit + 1) for mark in (". ", "? ", "! ", ", ", "; "))
        if cut < limit // 2:
            cut = remaining.rfind(" ", 0, limit + 1)
        if cut <= 0:
            cut = limit
        else:
            cut += 1
        pieces.append(remaining[:cut].strip())
        remaining = remaining[cut:].lstrip()
    if remaining:
        pieces.append(remaining.strip())
    return [piece for piece in pieces if piece]


def _wrap_lines(text: str, max_line_chars: int, max_lines: int) -> str:
    width = max(16, min(80, max_line_chars))
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and len(candidate) > width and len(lines) < max_lines - 1:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return "\n".join(lines[:max_lines])


def build_srt(
    segments: list[dict],
    *,
    actual: bool,
    split_long: bool = False,
    max_line_chars: int = 42,
    max_lines: int = 2,
    cue_texts: list[str] | None = None,
) -> SubtitleResult:
    if not segments:
        raise ValueError("Timeline khong co segment de xuat SRT")
    cursor = 0.0
    cue_number = 1
    output: list[str] = []
    any_subsegment_split = False
    for segment_index, segment in enumerate(segments):
        source_text = str(segment.get("text", ""))
        display_text = cue_texts[segment_index] if cue_texts and segment_index < len(cue_texts) else source_text
        speed = float(segment.get("speed", 1.0) or 1.0)
        pause = max(0.0, min(3.0, float(segment.get("pause_after", 0.0) or 0.0)))
        if actual:
            speech_duration = float(segment.get("speech_duration", segment.get("duration", 0.0)) or 0.0)
            if speech_duration <= 0:
                raise ValueError(f"Segment {segment_index + 1} chua co WAV hop le")
        else:
            speech_duration = _estimated_speech_seconds(source_text, speed)

        parts = _split_text(display_text, max_line_chars, max_lines) if split_long else [display_text]
        any_subsegment_split = any_subsegment_split or len(parts) > 1
        weights = [max(1, len(part)) for part in parts]
        weight_total = sum(weights)
        part_start = cursor
        for part, weight in zip(parts, weights):
            part_duration = speech_duration * weight / weight_total
            part_end = part_start + part_duration
            output.extend([
                str(cue_number),
                f"{_timestamp(part_start)} --> {_timestamp(part_end)}",
                _wrap_lines(part, max_line_chars, max_lines),
                "",
            ])
            cue_number += 1
            part_start = part_end
        cursor += speech_duration + pause

    timing = "actual-segment" if actual else "estimated"
    if any_subsegment_split:
        timing += "-subcue-estimated"
    return SubtitleResult("\n".join(output), cue_number - 1, cursor, timing)
