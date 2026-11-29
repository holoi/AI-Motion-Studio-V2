# M5.6 Dialogue Production Guide

Use the internal Piper CPU voices and the existing `m4-director/1` workflow. Do not start `D:\TaoGiongDoc`, create new characters, add models, or edit `characters/v2-records.js`.

## 1. Start

```bat
call start-studio.bat
```

Open `http://127.0.0.1:8300/v2/`. Health: `/api/v2/health`.

## 2. Script Studio — choose exactly one source of truth

- **Narration Mode**: the plain text editor is the only active editor. One narrator. Existing workflow is unchanged.
- **Dialogue Mode**: the structured editor is the only active editor. Use `Speaker`, `Instance`, `Character`, `Voice`, `Speed`, `Pause`, add/delete and ↑/↓ reorder. Save a revision.

`instanceId` is the character instance in the scene. It is not the voice ID and not the asset ID. Two instances may use the same asset as long as their `instanceId` values differ. Voice ID never infers the speaker.

The immutable script is never rewritten. `narration.text` is always derived from current dialogue lines and uses newlines between lines; `narration.originalText` keeps the selected immutable script version.

## 3. Voice Studio

In Dialogue Mode the narration panel is collapsed and the dialogue panel is primary. For each line:

- review speaker, instance, voice, text, speed, pause, duration and audio status;
- listen to a line;
- regenerate a single line after changing its voice;
- generate missing lines;
- merge WAV/MP3/SRT;
- listen to the full master;
- export WAV/MP3/SRT;
- push to Director only when `audioStale` is false.

After reload, the real merged state is restored from the project dialogue document. Do not treat the legacy narration "missing audio" message as a dialogue project error.

## 4. Director handoff

1. Export AI Context + instructions from Director Studio.
2. ChatGPT Web may author a Director JSON if the user really performs that step. QA-authored fixtures must say `QA-AUTHORED`.
3. Validate → Compile → Preview → Render.

Plan rules:

- `dialogueSegments[].character` must equal the segment `instanceId` from `instanceBindings`.
- Narrator segments use `talking:false`; narrator is off-screen and never opens a character mouth.
- Character segments use `talking:true` for the native speech path.
- Listener actions may run `together` on a different instance.
- Actions on the speaking instance must not overlap the speech window; the validator rejects them rather than silently shifting captions.
- Keep `contextRevision`, `dialogueRevision` and `audioRevision` from the exported context.
- Cover the full master timeline, including gaps and tail. Never stretch audio or change actual timestamps.

## 5. Performance contract

- Speech start/end come from `actual_start` / `actual_end`.
- `talking:true` maps to native scene runtime `say`; mouth motion is duration-driven, not phoneme-level lip-sync.
- `together` is used for listener reactions such as native `nod`.
- Only runtime-verified action IDs may be used. Catalog-only actions produce warnings and no visual approval.
- Camera uses native shot values (`wide`, `chest`, `full`, `face`). Keep continuity; do not switch mechanically after every line.
- Captions are on the master timeline, not camera-scaled.

## 6. Quality gates

Technical PASS does not grant voice-quality, visual or user acceptance. Keep those statuses PENDING until a human reviews the generated MP4 and voice performance.

No full M0–M5.5 regression is part of this workflow. Targeted checks only.
