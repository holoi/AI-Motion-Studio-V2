# C2 Integration Order Plan (Preflight)

Generated: 2026-12-06T12:00:00+07:00
Status: PLAN ONLY - NO RUNTIME WIRING PERFORMED

## Ranking criteria
1. Filesystem call-site count/surface
2. Module independence
3. Mutable-root count
4. Delete/move presence
5. Isolated testability
6. Production-impact risk
7. Ability to prove no write escape

## Candidate ranking (smallest/safest first)

| Rank | Candidate | Why | Main risk |
|---|---|---|---|
| 1 | **C2-A: m5_voice_service + m5_voice_proxy state/log path plumbing (opt-in only)** | Small surface (2 files, 2-3 path keys: `run_root`, `voice_worker_state_file`, `voice_worker_log_file`), no user data, no delete of user content (state file remove only), easy sandbox proof with temp roots and mocked subprocess/health; no voice data/model/audio migration | Process lifecycle/env/port still external; must not touch voice data dirs; stop() removes state file |
| 2 | C2-B: serve.py job/log output path for render/compile metadata only (`render_jobs_root`) | Narrower than full render; logs/json only | Still tied to subprocess workers writing outputs elsewhere |
| 3 | C2-C: m5_projects read/list path resolution (no write ops) | Central module but read-only slice limits damage | Hard to slice cleanly; same constants used by mutating ops; accidental bleed risk |
| 4 | C2-D: m5_projects full project/trash/lock/director roots | Covers core user-data domain | Contains create/move/delete/rmtree/quarantine; high blast radius |
| 5 | C2-E: v2_director/serve scene+render+output | Needed for Stage 1B isolation | Many subprocess outputs/temp/cwd/scene-audio/render dirs; highest complexity |
| 6 | C2-F: voice backend data roots/config | Needed for full QA isolation | Import-time mkdir/write side effects, model cache/HF cache, many endpoints, large data |

## Recommended vertical slice (first implementation)
**C2-A: opt-in PathManager wiring for voice service state/log only.**

### Scope
- Modules: `tools/m5_voice_service.py`, `tools/m5_voice_proxy.py` (minimal call sites that read/write STATE/LOG).
- PathManager keys: `run_root`, `voice_worker_state_file`, `voice_worker_log_file`.
- Keep default behavior identical when QA opt-in is absent.

### Required behavior (future implementation)
- Development default: resolve exactly current `ROOT/run/voice-service.json` and `ROOT/run/voice.log`.
- QA opt-in: explicit config/input (design needed) provides project_root+qa_root+run_id; resolve via PathManager and fail closed before any write/spawn if invalid.
- No fallback from invalid QA config to production.
- Do not redirect voice data/model/cache/audio roots in this slice.
- Do not start server/worker in unit tests; mock subprocess/health.

### Functions/call sites to change (planned)
- `m5_voice_service.py`: module constants/state/log resolution; `read_state/write_state/start/stop/status`; ensure run dir is created only at resolved run_root and only after valid config.
- `m5_voice_proxy.py`: state path resolution for `_port()`.

### Hardcoded paths remaining after C2-A
- All project/scene/render/output/director paths.
- All voice backend data/model/cache/log/registry paths.
- `m5_dialogue.AUDIO_ROOT`.
- serve.py V2_* roots and subprocess cwd/output assumptions.
- m5_projects roots/lock/smoke report path.

### Isolation proof for C2-A
- Unit tests with temp dirs: dev mode resolves existing defaults; QA mode resolves under QA run root.
- Integration smoke (sandbox): invoke state-writing functions with mocked process spawn/health against temp QA root; assert no file created under production `run/`.
- Invalid qa_root/run_id => fail before write.

### Explicitly not proven by C2-A
- Voice audio/data isolation.
- Project/dialogue/render isolation.
- Runtime QA isolation overall.
- Stage 1B readiness.

## Next-after-C2-A candidate
C2-B or C2-D depending on priority: if project CRUD isolation is prioritized, take m5_projects as a dedicated vertical slice with strict sandbox tests (create/list/save/trash/restore/delete-permanent) before touching render/voice data. This is larger and riskier than C2-A.
