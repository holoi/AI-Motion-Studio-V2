# Recovery Candidates

## Available recovery sources checked
- `HEAD:modules/voice/backend/main.py` — available (used for forensic diff). **Not a valid baseline for pre-existing dirty changes**.
- `git stash list` — empty.
- `modules/voice/backend/__pycache__` — exists (bytecode only, not reliable source recovery).
- `modules/voice/backend/*.bak*` / backup files — none found.
- VS Code Local History / workspaceStorage / appdata backup — no matching main.py history found by name scan (limited scan; no destructive search).
- Stage 1B.3 scratch patch scripts in `D:\AMS_QA_STAGE1B2\20261210-031500\_harness\` — contain reconstruction script (`restore3.py`) that rebuilt middle section from HEAD + intended Stage 1B.3 changes. Useful to understand what happened, **not** a pre-Stage-1B.3 dirty baseline.

## Missing/needed for perfect proof
- A pre-Stage-1B.3 snapshot of dirty `modules/voice/backend/main.py` (or patch) was not captured before modification.

## Recovery recommendation
- **No restore action recommended now.** No concrete missing function/block was proven.
- Do **NOT** restore `HEAD` over current `main.py` (would destroy pre-existing dirty QA/runtime-path work and Stage 1B.3 changes).
- If user has an external editor buffer / unsaved-history copy of pre-1B.3 `main.py`, capture it as a snapshot file under a new evidence folder for diffing before any edit.
- If any specific lost behavior is reported, recover only that exact block using a verified candidate and minimal diff.
