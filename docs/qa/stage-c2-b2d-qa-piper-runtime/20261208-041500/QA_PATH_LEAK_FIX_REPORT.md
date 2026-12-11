# QA Path/Network Leak Fix Report

## Fixed (minimal)
1. `modules/voice/backend/main.py` `_is_vieneu_downloaded()`
- QA mode: no `Path.home()` / no user-home HF cache inspection. Checks only allowed read-only resource root `get_resource_dir()/huggingface/hub`.
- Dev mode: preserved existing behavior.
- Test: `vieneu_downloaded_no_home_in_qa` PASS (Path.home not called).

2. `modules/voice/backend/main.py` `_build_catalog()`
- QA mode: offline/local-only. No `_get_file_sizes()`/HfApi/network metadata calls. Returns local existing counts and `size_unverified=true` for non-vieneu resources; vieneu target not exposed as home-cache.
- Dev mode: preserved existing behavior.
- Test: `catalog_offline_no_hf_sizes_in_qa` PASS (`sizes_calls=0`).

3. `modules/voice/backend/main.py` `/tts/load_model`
- QA mode: blocks VieNeu/turbo load with HTTP 403 (`use existing Piper model only`).
- Dev mode: unchanged.
- Test: `load_model_vieneu_blocked_in_qa` PASS (403).

4. `/tts/start_download` remained blocked in QA (403) - PASS.

## Not changed
- No model download. No VieNeu load. No FFmpeg/render. No production path fallback added.
