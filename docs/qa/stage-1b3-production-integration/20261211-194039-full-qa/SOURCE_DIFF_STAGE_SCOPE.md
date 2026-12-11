# Source Diff and Stage Scope

- Repo: `D:\AI-Motion-Studio-V2`
- Branch: `master`
- HEAD before and after: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- No commit, push, stage, reset, restore, checkout, clean or stash was performed.

## Git status summary

| State | Before | After |
|---|---:|---:|
| Tracked modified | 22 | 23 |
| Staged | 0 | 0 |
| Deleted | 0 | 0 |
| Untracked status lines | 485 | 485 |

The pre-existing 22 tracked modifications are unchanged; none disappeared. Git groups the
already-untracked `tools/tests/` and `docs/qa/` paths, so adding files inside them does not change
the untracked line count.

Raw evidence: `SOURCE_GIT_STATUS_BEFORE.txt`, `SOURCE_GIT_STATUS_AFTER.txt`
(also `HEAD_BRANCH.txt`, `HEAD_SHA.txt`).

## Tracked source change made by this stage

Only one tracked source file was changed:

### `tools/v2_director.py` — accept 1280×720 landscape

Rationale: Gate F requires a 1280×720 landscape render, while the project settings layer already
supports 320–4096. The Director adapter was over-restricted to 1920×1080 and 1080×1920.

```diff
@@ -1924,8 +1924,14 @@ def create_project(payload):
         return None, 'orientation: landscape or vertical'
     resolution = payload.get('resolution') or ({'width': 1920, 'height': 1080} if orientation == 'landscape'
                                                else {'width': 1080, 'height': 1920})
-    if not isinstance(resolution, dict) or resolution.get('width') not in (1920, 1080) or resolution.get('height') not in (1080, 1920):
-        return None, 'resolution: 1920x1080 or 1080x1920'
+    allowed = {(1920, 1080), (1280, 720), (1080, 1920)}
+    if not isinstance(resolution, dict):
+        return None, 'resolution: 1920x1080, 1280x720 or 1080x1920'
+    width, height = resolution.get('width'), resolution.get('height')
+    if (isinstance(width, bool) or not isinstance(width, int)
+            or isinstance(height, bool) or not isinstance(height, int)
+            or (width, height) not in allowed):
+        return None, 'resolution: 1920x1080, 1280x720 or 1080x1920'
     if (orientation == 'landscape') != (resolution['width'] > resolution['height']):
         return None, 'resolution does not match orientation'
     fps = int(payload.get('fps') or 30)
```

Existing portrait and 1080p landscape behavior remains. `fps == 30` and orientation matching
remain enforced. Test: `tools/tests/test_stage1b3_director_resolution.py` with 6 test cases
(accept 1280×720 landscape; keep existing resolutions; reject 1280×720 vertical, 2560×1440,
60 FPS and malformed resolution). All 6 pass.

## New non-production files

- `tools/tests/test_stage1b3_director_resolution.py` (new test)
- `docs/qa/stage-1b3-production-integration/20261211-194039-full-qa/` (new QA evidence,
  reports, harness scripts, frames, renders and listening samples)
- QA mutable data outside the repo: `D:\AMS_QA_STAGE1B3\20261211-194039-full-qa\`

## Not changed by this stage

- `modules/voice/backend/main.py` was **not modified**. It was already dirty before the run.
- No production data, logs, cache, trash, settings or registry paths were written.
- No models or dependencies were downloaded.
- No port 8130 worker was started.
- No historical QA evidence was deleted or overwritten.

## Known pre-existing issue observed

`tools.tests.test_c2b2a1_voice_task_audio_paths.test_static_routing_audit` fails because the test
expects `chunk_path_obj.is_relative_to(td)` in `merge_chunks`, but the current `main.py` still
resolves manifest chunk audio paths without that containment check. This was present before
Stage 1B.3 and was not introduced or fixed here. Gate C/D used backend-generated 12-hex task IDs
and did not exercise tampered manifest paths. See `REGRESSION_TESTS.json`.
