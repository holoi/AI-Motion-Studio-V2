| Function/Feature | Baseline expected | Current source | Status |
|---|---|---|---|
| QA Path.home isolation (C2-B2D.1 marker) | UNKNOWN (no pre-1B.3 snapshot; marker '_safe_home/C2-B2D.1' not found in HEAD or current) | No explicit C2-B2D.1/_safe_home marker; current contains mode-aware _resource_defs() that avoids Path.home() in QA mode but still uses Path.home() in dev/legacy fallback branches (5 occurrences total). | UNKNOWN |
| Mode-aware resource definitions | Present in current dirty baseline (inferred from markers/diff) | `_resource_defs()` exists; QA mode uses VOICE_PATHS/resource dirs; dev uses get_voices_dir()/Path.home fallback. | PASS (present now; pre-1B.3 delta UNKNOWN) |
| QA catalog local/offline behavior | Present in current dirty baseline (inferred) | `_resource_defs()` returns QA-local dirs when mode==qa; VieNeu load blocked in QA (`QA mode: VieNeu load blocked`). | PASS (present now; pre-1B.3 delta UNKNOWN) |
| VieNeu QA restrictions | Present in current dirty baseline (inferred) | `load_model` blocks VieNeu in QA mode; _resource_defs avoids Path.home in QA. | PASS (present now; pre-1B.3 delta UNKNOWN) |
| Existing TTS generation (_run_generation) | Present in HEAD and baseline | `_run_generation` exists; Stage 1B.3 modified chunk export/timing only; syntax compiles; targeted tests pass for helpers. | PASS (function present; line-level pre-1B.3 delta UNKNOWN) |
| Existing merge_chunks | Present in HEAD and baseline | `merge_chunks` exists; no Stage 1B.3 diff inside merge logic except earlier context untouched; uses speech_duration/actual_end/pause_after semantics preserved. | PASS (present; semantic preservation likely, full pre-1B.3 delta UNKNOWN) |
| Existing regenerate_chunk | Present in HEAD and baseline | `regenerate_chunk` exists; Stage 1B.3 changed export/duration metadata to raw+processed+trim_info. | PASS (function present; behavior intentionally changed for trim integration) |
| Existing task lifecycle/endpoints | Present in HEAD | No function defs missing vs HEAD; endpoint defs still present; py_compile passes. | PASS (no missing defs detected) |
| Existing manifest/audio metadata | Present in HEAD | `segments.json`/manifest fields still written; added raw_audio_path/trim_info; pause_baked_in remains False. | PASS (extended, not removed) |
| Stage 1B.3 trim helper | Expected new | `_trim_trailing_silence` present. | PASS |
| Stage 1B.3 export raw+processed | Expected new | `_export_chunk_audio` exports raw+processed WAV. | PASS |
| Stage 1B.3 cache invalidation | Expected new | `_segment_audio_key` schema 3 includes trim policy; targeted test passes. | PASS |
| Stage 1B.3 speech_duration/actual_end uses processed audio | Expected new | generate/regenerate set speech_duration from processed audio; merge uses speech_duration. | PASS (code path present) |
| Stage 1B.3 pause_after semantics | Expected preserved | merge still appends pause_after when not pause_baked_in; no bake-in added. | PASS |
| config.py Stage 1B.3 constants | Expected new | Trim constants present. | PASS |
| scene_build.py portrait-only layout | Expected new | Vertical defaults changed; landscape unchanged. | PASS |
