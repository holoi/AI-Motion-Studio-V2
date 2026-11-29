# M5.5 Dialogue Studio — User Guide

This guide covers the multi-voice dialogue flow in the local AI-Motion-Studio V2 UI. It uses only the two existing internal Piper CPU voices: **Minh Quang** (`minhquang`) and **Ngọc Huyền** (`ngochuyen`).

## 1. Before you start

- Open the Studio server at `http://127.0.0.1:8300`.
- The internal Voice Worker must be running; Voice Studio shows engine health.
- Create or select a project in the unified M5 project list.
- Use existing character records only. No new character is created by Dialogue Mode.

## 2. Write the script

1. Open **Kịch bản** (`v2/script.html`).
2. Select the project.
3. In panel **Hội thoại nhiều người nói (M5.5)** choose:
   - **Narration Mode** for a single off-screen narrator; or
   - **Dialogue Mode** for multiple speakers.
4. Enter one line per sentence in the form:

   ```text
   Người dẫn chuyện: Một buổi sáng nọ.
   Nhân vật A: Ủa, nay đi đâu sớm vậy?
   Nhân vật B: Đi làm chứ đi đâu!
   ```

5. Click **Phân tách & kiểm tra**.
6. Review the generated rows before saving:
   - `Lời thoại` — the actual spoken text; labels are not spoken.
   - `Nhân vật` — bind a speaking line to an existing character, or leave empty for the off-screen narrator.
   - `Giọng` — choose `minhquang` or `ngochuyen`.
   - `Tốc độ` — `0.8`–`1.2`.
   - `Nghỉ sau` — `0`–`3` seconds after the line.
7. Click **Lưu revision hội thoại**.

> Plain `Speaker: line` parsing is a convenience, not an automatic final script. Always review speaker labels and character bindings before generating audio.

## 3. Generate multi-voice audio

1. Open **Voice Studio** (`v2/voice.html`) with the same project selected.
2. Confirm the **Hội thoại nhiều người nói · Voice Engine thật** panel shows the saved line count and audio revision.
3. Click **Tạo audio tất cả câu**.
4. Click **Làm mới trạng thái** until all lines are done. Status uses the real task state; no estimated timing is substituted.
5. Optional per-line actions:
   - **Nghe** previews one line with the selected voice (limited to preview length in the backend).
   - **Tạo lại** regenerates only that line. The other chunk audio is preserved.
6. Click **Ghép audio & đính kèm** to merge the real speech chunks with the chosen pauses. The project receives WAV, MP3, SRT and narration metadata.
7. Download links become available for MP3, WAV and SRT.

Changing text, speaker, character binding, voice, model fingerprint, speed or pause invalidates that audio revision. If a revision becomes stale, regenerate the affected line and merge again before Director handoff.

## 4. Inspect the timeline

1. Open **Timeline** (`v2/timeline.html`) with the project selected.
2. The segment table shows speaker, character binding, voice, measured start/end time, pause and timing source.
3. Times come from `actual_start` / `actual_end` measured after merge, not from estimated planning fields.

The timeline indicates which character is speaking. It does **not** provide phoneme-level lip-sync.

## 5. Hand off to Director

1. After a successful merge, return to Voice Studio.
2. Click **Đẩy sang Director**.
3. Open the linked Director project.
4. The Director AI context contains the dialogue mode, speakers, character bindings, voice IDs, model fingerprints and measured segment timing, with `estimatedFieldsUsed: false`.

Director receives speaking-character metadata only. It does not receive phoneme timing or a lip-sync claim.

## 6. Voice and character rules

- `narrator` is off-screen and has no character instance.
- Speaker ID is not a character ID: `nhan_vat_a` may be bound to the existing `default` character, and `nhan_vat_b` to `vet`.
- Two speakers may use the same voice; two characters may share a speaker label only if you intentionally bind them that way. Review the grid.
- Only `minhquang` and `ngochuyen` are offered. Their identity comes from local model fingerprints; region/dialect is not asserted.
- Supported native controls are speed and pause placement. Emotion, prosody, word emphasis and pitch contour are not asserted as supported.

## 7. Troubleshooting

| Symptom | Action |
|---|---|
| Audio is marked stale | Regenerate the changed line, then merge again. |
| A line uses the wrong voice | Change `Giọng` in Voice Studio, regenerate that line, then merge. |
| A speaker is not speaking in Director | Bind the line to an existing character; off-screen narrator lines remain non-speaking. |
| Parse creates an unexpected speaker | Edit the label in the script or fix the binding in the review grid before saving. |
| Engine health is unavailable | Start the local Voice Worker, then reopen Voice Studio. |
| Director push is disabled | Complete a successful merge first. |

## 8. What this flow does not do

- No new character, new species, new rig, anthropomorphic character or mascot is introduced.
- No voice clone, cloud service or paid API is used.
- No phoneme-level lip-sync is claimed.
- No render is triggered by this flow; render remains a separate, optional step.
- Voice naturalness, visual appearance and final acceptance require your own review.
