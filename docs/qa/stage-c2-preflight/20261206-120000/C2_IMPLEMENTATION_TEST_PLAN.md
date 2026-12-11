# C2 Implementation Test Plan (Preflight - plan only)

No write/delete/generation tests were executed in C2-Preflight. This is a plan for future implementation milestones.

## Global rules
- Use temp sandbox roots only; never real project IDs/data.
- Record before/after snapshots (tree + hashes) for production roots and QA root.
- Fail closed on invalid config before any write.
- Cleanup only artifacts created by the test under temp sandbox.
- No server/worker/model download/compile/TTS/render unless explicitly isolated and required.

## Cases

### TP-01 Default development path compatibility
- Input: no QA opt-in / default config.
- Expected: resolved paths identical to current defaults (e.g. run/voice-service.json, v2/projects etc. for targeted module).
- Evidence: unit test assertions + JSON snapshot.
- PASS/FAIL: exact match.
- Timeout: 30s.

### TP-02 QA mode uses QA run root
- Input: valid project_root + qa_root outside project + valid run_id.
- Expected: targeted mutable files resolve under `<qa_root>/<run_id>/...`; no production path used.
- Evidence: resolved path assertions; sandbox tree.
- PASS/FAIL: all targeted paths under QA run root.

### TP-03 Invalid QA root rejected
- Input: empty/relative, QA root inside project_root, symlink escape.
- Expected: ValueError/fail-closed; no file/process action.
- Evidence: exception type/message; filesystem snapshot unchanged.
- PASS/FAIL: no mutation.

### TP-04 Invalid run_id rejected
- Input: `..`, separators, absolute, empty.
- Expected: fail closed before any write.
- Evidence: exception + no QA dir created.

### TP-05 Mutable root cannot escape QA root
- Input: crafted run_id/path join attempts / symlinked qa_root.
- Expected: containment check blocks.
- Evidence: test logs + snapshots.

### TP-06 Production and QA separation
- Input: same operation in QA mode.
- Expected: production target files unchanged; QA target files changed only inside sandbox.
- Evidence: before/after hashes for production roots.

### TP-07 Lock/cache/log/state isolation
- Input: operation touching lock/state/log.
- Expected: lock/state/log created only in QA sandbox.
- Evidence: path assertions + tree diff.

### TP-08 Create/read/update/delete sandbox only (module-specific)
- Input: CRUD sequence on temp IDs in QA sandbox.
- Expected: only sandbox affected.
- Evidence: operation results + tree/hash snapshots.
- Note: do not use real project data.

### TP-09 Subprocess output sandbox only
- Input: compile/render worker mocked or sandboxed command.
- Expected: logs/job/output/temp only under QA sandbox.
- Evidence: job json/log paths + tree.

### TP-10 New QA run does not alter production or prior run
- Input: run_id A then run_id B.
- Expected: A and B isolated; production unchanged.

### TP-11 Symlink/junction/reparse escape
- Input: junction/symlink under QA root pointing outside.
- Expected: reject or resolve-and-block before write.
- Evidence: Windows-specific test result; mark SKIPPED_ENVIRONMENT_LIMITATION if cannot create.

### TP-12 Post-run cleanup/process check
- Input: after sandbox test.
- Expected: no stray process; temp sandbox removed by test harness; production untouched.
- Evidence: process list filtered by test PID/tag; cleanup log.
