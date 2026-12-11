# GIT_RECOVERY_AUDIT — M5.12 Recovery Forensic

**Date**: 2026-12-04  
**Workspace**: `D:\AI-Motion-Studio-V2`  
**Audit mode**: Read-only Git inspection + report only. No reset/clean/restore/checkout/commit/push. No project files modified except creation of this audit report and temporary forensic helper scripts in repo root.

## 1. Executive Answer

| Question | Answer |
|---|---|
| Có khôi phục chính xác được M5.12 từ Git không? | **KHÔNG.** Không tìm thấy commit nào trong Git chứa trạng thái M5.12. |
| Commit nào tương ứng? | **Không có.** Các artifact M5.12 tồn tại ở working tree nhưng là **untracked** và chưa từng được commit. |
| Bản recovery riêng có khởi động được không? | **CHƯA THỰC HIỆN.** Không tạo worktree recovery tại commit M5.12 vì không có commit M5.12 được xác minh. Không tạo recovery gần đúng theo yêu cầu. |
| Dự án gốc còn nguyên vẹn không? | **CÓ, theo kiểm tra trong phạm vi audit.** Không thực hiện thao tác Git ghi đè. Không xóa/di chuyển file dự án. Chỉ tạo report và script forensic tạm ở repo root (untracked). |

## 2. Git HEAD / Branch / Worktree

- **HEAD**: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- **HEAD message**: `Maintenance 03: run-owned QA scratch and read-only Storage Manager`
- **Branch**: `master`
- **Tracking**: `origin/backup/m5.2-wip` (ahead 12)
- **Worktrees** (`git worktree list`): only `D:/AI-Motion-Studio-V2  a0592ed [master]`
- **Stash**: none (`git stash list` empty)
- **Tags**: none (`git tag -n` empty)

## 3. Commands Executed (Read-only)

Executed from `D:\AI-Motion-Studio-V2`:

1. `git status --short --branch --untracked-files=all`
2. `git log --all --graph --decorate --oneline -30`
3. `git reflog --all --date=iso -50`
4. `git branch -avv`
5. `git tag -n`
6. `git stash list`
7. `git diff --stat`
8. `git diff --cached --stat`
9. `git diff --name-status`
10. `git log --all --oneline -- docs/qa/m5-12/`
11. `git log --all --oneline -- docs/M5_12_CURRENT_STATE.md docs/M5_12_MOTION_PROBE_VALIDATION.md`
12. `git log --all --oneline -- tools/m512_*.py`
13. `git ls-files -- <M5.12 paths>`
14. `git ls-files -- <M5.13/M5.14/HOTFIX paths>`
15. `git log --all --grep=M5.12 --grep=m5-12 --grep=m512 -i --oneline`
16. `git worktree list`
17. `git show --name-status --oneline a0592ed`
18. `git rev-parse HEAD`

Raw outputs captured in temporary files: `git_forensic_phase_a.txt`, `git_forensic_phase_a2.txt`, `git_forensic_phase_a3.txt`, `phase_b_results.txt`, `phase_b_results2.txt`, `git_forensic_combined.txt` (audit helpers; untracked).

## 4. Verification of Target Commit `a0592ed`

Commit `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` was explicitly checked:

- **Not M5.12**. It is Maintenance 03.
- `git show --name-status --oneline a0592ed` contains Maintenance 03 files (`docs/maintenance/maintenance-03/*`, `tools/m5_storage_manager.py`, `tools/qa_scratch.py`, `v2/storage.html`, etc.).
- It does **not** contain M5.12 docs/evidence/tools.

## 5. M5.12 Artifact Presence vs Git Tracking

### 5.1 Required M5.12 files (working tree check)

| Path | Exists in working tree | Size (bytes) | Tracked in Git (`git ls-files`) | In Git history (`git log --all -- <path>`) |
|---|---:|---:|---|---|
| `docs/M5_12_CURRENT_STATE.md` | YES | 11229 | NO | NO |
| `docs/M5_12_MOTION_PROBE_VALIDATION.md` | YES | 15285 | NO | NO |
| `docs/qa/m5-12/runtime-motion-probe.json` | YES | 1342187 | NO | NO |
| `docs/qa/m5-12/runtime-motion-metrics.json` | YES | 330590 | NO | NO |
| `docs/qa/m5-12/contact-metrics.json` | YES | 193902 | NO | NO |
| `docs/qa/m5-12/sampling-validation.json` | YES | 3670 | NO | NO |
| `docs/qa/m5-12/preview.html` | YES | 9552 | NO | NO |
| `docs/qa/m5-12/key-poses.html` | YES | 2493 | NO | NO |
| `tools/m512_*.py` | YES (3 files) | — | NO | NO |

M5.12 tools present: `tools/m512_preview_capture.py`, `tools/m512_probe_runner.py`, `tools/m512_validate_probe.py`.

### 5.2 Conclusion for M5.12

- **No commit contains M5.12 artifacts.**
- `git log --all --oneline -- docs/qa/m5-12/` → empty.
- `git log --all --oneline -- docs/M5_12_CURRENT_STATE.md docs/M5_12_MOTION_PROBE_VALIDATION.md` → empty.
- `git log --all --oneline -- tools/m512_*.py` → empty.
- `git ls-files` for M5.12 paths → empty.
- `git log --all --grep=M5.12 --grep=m5-12 --grep=m512 -i --oneline` → empty.

**Therefore, there is no verifiable Git commit corresponding to "state after M5.12 completion".** M5.12 evidence exists only as untracked working-tree files.

## 6. M5.13 / M5.14 / HOTFIX-AR-01 Git Status

| Scope | Working tree presence | Tracked in Git | Committed |
|---|---|---|---|
| M5.13 docs/evidence (`docs/M5_13_*`, `docs/qa/m5-13/*`, `tools/m513_*.py`) | Present as untracked (`??`) | NO (`git ls-files` empty) | NO |
| M5.14 docs/evidence/tools (`docs/M5_14_*`, `docs/qa/m5-14/*` not shown as tracked, `tools/m514_*.py`) | Present as untracked (`??`) | NO (`git ls-files` empty) | NO |
| HOTFIX-AR-01 docs (`docs/qa/action-review-hotfix-01/*`, `docs/PROJECT_STATUS.md`) | Present as untracked (`??`) | NO (`git ls-files` empty) | NO |
| HOTFIX code impact in `v2/scene.html` | **Modified tracked file (`M`)** | YES (tracked file modified, unstaged) | **Not committed** |
| Other HOTFIX/M5-era docs (`FINAL_HOTFIX_AR_01_SUMMARY.md`, `FINAL_SUMMARY.md`) | Untracked (`??`) | NO | NO |

**Important**: M5.13/M5.14/HOTFIX artifacts are mostly untracked. Some runtime/UI files are modified but unstaged; these modifications may include post-M5.12 work. I did not attribute each line to a milestone because that requires deeper blame/diff analysis and risks guesswork.

## 7. Working Tree Changes After HEAD (Uncommitted)

### 7.1 Modified tracked files (`git diff --name-status`)

```
M characters/v2-records.js
M dist/character.iife.js
M dist/character.slim.js
M docs/M5_CHATGPT_WEB_HANDOFF.md
M modules/voice/backend/config.py
M modules/voice/backend/main.py
M runtime/rig-svg.js
M tools/serve.py
M v2/scene.html
M v2/storage.html
```

`git diff --stat`: 10 files changed, 449 insertions(+), 25 deletions(-).  
`git diff --cached --stat`: empty (nothing staged).

### 7.2 Untracked files

`git status --short --branch --untracked-files=all` shows many `??` entries, including M5.9–M5.14 docs/evidence, QA/maintenance docs, tools (`m512/m513/m514`, etc.), v2 data/project files, evidence fixtures, and audit helper scripts created during this audit. See Phase A raw output in `git_forensic_phase_a.txt` for full list.

## 8. Recovery Worktree (Phase C)

**Not created.** 

Reason: Phase C requires a verified commit containing the exact M5.12 state. No such commit exists in local refs, reflog, stash, tags, or other branches. Creating a worktree from `a0592ed` or any other commit would not be an M5.12 recovery and would violate "Không tạo một trạng thái M5.12 giả... Không tự ý rollback gần đúng."

- Requested recovery path `D:\AI-Motion-Studio-V2-M512-RECOVERY`: **not created**.
- Existing worktrees: only main repo.

## 9. Boot Check (Phase D)

**Not executed in M5.12 recovery worktree** because no verified M5.12 recovery worktree exists.

No recovery server started, no ports occupied, no project processes killed. The main project was not booted/stopped by this audit.

## 10. Recovery Options (Report Only — No Action Taken)

Because M5.12 is not in Git, exact Git recovery is not possible. Possible safe options to discuss with user:

1. **Preserve current working tree as-is** (recommended first). Do not rollback. Treat current untracked M5.12 files as the only M5.12 evidence copy.
2. **Create a safety backup copy** of the entire working directory (including untracked files) to a separate location before any further experiments. This is file-copy backup, not Git rollback.
3. **Create a worktree from HEAD (`a0592ed`)** only for comparison/boot diagnosis — **explicitly not M5.12**. It would represent Maintenance 03 plus committed history, without untracked M5.12/M5.13/M5.14/HOTFIX artifacts and without current unstaged tracked modifications.
4. **Selective file-level reconstruction** is risky: combining untracked M5.12 artifacts with a non-M5.12 commit can create an inconsistent fake state. Not recommended without explicit user decision and clear labeling.

I did not perform any of these options.

## 11. Data Integrity / Safety Confirmation

- No `git reset --hard`, `git clean`, `git restore`, `git checkout` (state-changing), branch/tag/stash deletion, commit, or push performed.
- No M5.13/M5.14/HOTFIX/evidence files deleted.
- No original project files intentionally modified.
- Files created by this audit (untracked): `docs/qa/m5-12-recovery/GIT_RECOVERY_AUDIT.md` and temporary `git_forensic_*.py` / result `.txt` files in repo root. These do not overwrite existing project source/evidence.
- `v2/scene.html`, `runtime/rig-svg.js`, and other modified tracked files were **not changed by this audit**; they were already modified before audit commands.

## 12. Final Verdict

- **M5.12 exact Git recovery: NOT POSSIBLE** with current repository state.
- **Reason**: M5.12 artifacts exist only in working tree as untracked files; no commit/tag/stash/branch/reflog contains them.
- **Current project state**: contains uncommitted tracked modifications and many untracked M5.12-M5.14/HOTFIX artifacts; should be preserved carefully before any recovery attempt.
- **Next step**: wait for user confirmation on which safe option to take (backup copy, diagnostic worktree from HEAD, or other). No rollback performed.
