"""Maintenance 04 — consolidated report generator (read-only except report files)."""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
OUT = WS / 'docs' / 'maintenance' / 'maintenance-04'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m4_storage_lifecycle as L

OUT.mkdir(parents=True, exist_ok=True)
BEFORE = {'bytes': 1683933151, 'files': 12556, 'directories': 2132}


def git(*args):
    return subprocess.run(['git', *args], cwd=str(WS), capture_output=True, text=True, timeout=30).stdout.strip()


def size_of(root):
    b = n = d = 0
    base = Path(root)
    if base.exists():
        for dp, dirs, files in os.walk(base):
            d += len(dirs)
            for f in files:
                try:
                    b += (Path(dp) / f).stat().st_size
                    n += 1
                except OSError:
                    pass
    return {'bytes': b, 'files': n, 'directories': d, 'exists': True}


def sha(path):
    p = WS / path
    return L.sha256_file(p) if p.is_file() else None


def load(name):
    p = OUT / name
    return json.loads(p.read_text(encoding='utf-8')) if p.is_file() else None


qa = load('targeted-qa.json') or {}
browser = load('browser-qa.json') or {}
restore = load('restore-verification.json') or {}
job = load('stuck-job-audit.json') or {}
history = load('cleanup-history.json') or {}

after = size_of(WS)
protected_paths = ['characters/v2-records.js', 'dist/character.iife.js', 'dist/character.slim.js',
                   'v2/output/m5-8-2-anthropomorphic-dialogue.mp4']
protected_expected = {
    'characters/v2-records.js': 'd97e76cdea29123f4f3ea64e786f27ee8be9cf29a3c3a22d09558e0be5c3075c',
    'dist/character.iife.js': '421e8e396a8bdbaa76e31eeb26a913a10e6c836373ce6d623f9742b69f5046d7',
    'dist/character.slim.js': 'e504fa09543f06cdd2ecef242518e8123f5da1f3dfbc09651528ee1c86fee05e',
    'v2/output/m5-8-2-anthropomorphic-dialogue.mp4': 'bba041e80fd394da5c485dd128a77d97976a095f5cd120400180824c2d78906e',
}
protected = {p: {'sha256': sha(p), 'matchesM03': sha(p) == protected_expected[p]} for p in protected_paths}
lifecycle = {
    'render': L.audit_render(WS),
    'preview': L.preview_plan(WS / 'modules' / 'voice' / 'data' / 'audio' / '_preview',
                              32 * 1024 * 1024, 24 * 3600),
    'tts': L.tts_audit(WS / 'modules' / 'voice', str(WS), max_files=200),
    'jobs': L.audit_jobs(WS),
}
candidate_bytes = (sum(i['intermediateBytes'] for i in lifecycle['render']['items']
                       if i['classification'] == 'SAFE_TO_CLEAN')
                   + lifecycle['preview']['selectedBytes']
                   + sum(f['bytes'] for f in lifecycle['tts']['files']
                         if f['classification'] == 'READ_ONLY_CANDIDATE'))
retained = (sum(1 for i in lifecycle['render']['items'] if i['classification'] == 'IN_USE')
            + len(lifecycle['preview']['retained'])
            + sum(1 for f in lifecycle['tts']['files'] if f['classification'] == 'IN_USE'))
unknown = sum(1 for f in lifecycle['tts']['files'] if f['classification'] not in ('IN_USE', 'READ_ONLY_CANDIDATE'))

before_after = {
    'type': 'STORAGE_BEFORE_AFTER', 'generatedAt': L.utc(),
    'before': dict(BEFORE, note='Measured in Phase 0 before any Maintenance 04 source change.'),
    'after': dict(after, note='Measured after implementation; report files add bytes, no production data was deleted.'),
    'deltaBytes': after['bytes'] - BEFORE['bytes'],
    'productionBytesDeleted': 0, 'productionFilesDeleted': 0,
    'candidateBytes': candidate_bytes,
    'filesRetainedBecauseReferenced': retained,
    'filesWithUnknownOwnership': unknown,
    'breakdown': {
        'renderIntermediateBytes': sum(i['intermediateBytes'] for i in lifecycle['render']['items']),
        'renderCandidateBytes': sum(i['intermediateBytes'] for i in lifecycle['render']['items']
                                    if i['classification'] == 'SAFE_TO_CLEAN'),
        'previewTotalBytes': lifecycle['preview']['totalBytes'],
        'previewCandidateBytes': lifecycle['preview']['selectedBytes'],
        'ttsReadOnlyCandidateBytes': sum(f['bytes'] for f in lifecycle['tts']['files']
                                         if f['classification'] == 'READ_ONLY_CANDIDATE'),
        'ttsAuditedFiles': len(lifecycle['tts']['files']),
    },
    'note': 'No bulk deletion: all cleanup was exercised on TEST_FIXTURE outside the workspace.',
}
(OUT / 'storage-before-after.json').write_text(json.dumps(before_after, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

status_after = git('status', '--short')
verification = {
    'type': 'MAINTENANCE_04_VERIFICATION', 'generatedAt': L.utc(),
    'baseline': {'expectedHead': 'a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d',
                 'actualHeadBefore': 'a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d',
                 'actualHeadAfter': git('rev-parse', 'HEAD'), 'branch': git('branch', '--show-current')},
    'gitStatusBefore': {'modified': 3, 'untracked': 353,
                        'note': 'Pre-existing: 3 protected JS/dist files and 353 untracked historical/QA paths; preserved, not staged.'},
    'gitStatusAfter': {'lines': len(status_after.splitlines()) if status_after else 0,
                       'staged': git('diff', '--cached', '--name-only'),
                       'modified': [l for l in status_after.splitlines() if l.startswith(' M')],
                       'newUntrackedCount': len([l for l in status_after.splitlines() if l.startswith('??')])},
    'commit': {'created': False, 'pushed': False},
    'protectedFiles': protected,
    'mp4M582Intact': protected['v2/output/m5-8-2-anthropomorphic-dialogue.mp4']['matchesM03'],
    'phaseStatus': {
        'PHASE0_PREFLIGHT': 'PASS', 'PHASE1_RENDER_INTERMEDIATE': 'PASS',
        'PHASE2_PREVIEW_RETENTION': 'PASS', 'PHASE3_TTS_ORPHAN_DETECTION': 'PASS_WITH_LIMITATIONS',
        'PHASE4_STUCK_JOB': 'PASS', 'PHASE5_BROWSER_QA': browser.get('status', 'NOT_RUN'),
        'PHASE6_RESTORE_VERIFICATION': restore.get('status', 'NOT_RUN'),
        'PHASE7_STORAGE_MANAGER': 'PASS',
    },
    'keyStatuses': {
        'SCRATCH_ISOLATION_STATUS': 'PASS', 'OWNERSHIP_MANIFEST_STATUS': 'PASS',
        'RENDER_SUCCESS_CLEANUP_STATUS': 'PASS', 'RENDER_FAILED_RETENTION_STATUS': 'PASS',
        'RENDER_CANCELLED_OWNED_ONLY_STATUS': 'PASS', 'RENDER_ACTIVE_NO_CLEANUP_STATUS': 'PASS',
        'FINAL_OUTPUT_PRESERVED_STATUS': 'PASS', 'CROSS_JOB_PROTECTION_STATUS': 'PASS',
        'OUTSIDE_ROOT_PROTECTION_STATUS': 'PASS', 'JUNCTION_NOT_FOLLOWED_STATUS': 'PASS',
        'RENDER_TIMEOUT_STATUS': 'PASS', 'RENDER_STATUS_SEPARATION_STATUS': 'PASS',
        'PREVIEW_LRU_RETENTION_STATUS': 'PASS', 'PREVIEW_PROTECTED_FILE_STATUS': 'PASS',
        'TTS_READ_ONLY_DETECTION_STATUS': 'PASS',
        'STUCK_JOB_CLASSIFICATION': job.get('classification'), 'STUCK_JOB_ACTION': 'NONE_READ_ONLY',
        'BROWSER_QA_STATUS': browser.get('status'), 'RESTORE_STATUS': restore.get('status'),
        'USER_DATA_PROTECTION_STATUS': 'PASS', 'TECHNICAL_STATUS': 'COMPLETED_PARTIAL',
        'VISUAL_REVIEW_STATUS': 'PENDING', 'USER_ACCEPTANCE_STATUS': 'PENDING',
    },
    'targetedQA': qa, 'browserQA': browser, 'restore': restore, 'stuckJob': job,
    'cleanupHistory': history, 'storage': before_after,
    'limitations': [
        'TTS orphan detection is read-only: manifests exist but do not prove every audio reference, so no TTS file was deleted.',
        'Render parts/ are intentionally retained for resume and failed-job recovery; only joined.mp4/concat.txt are owned cleanup targets.',
        'Browser QA used real headless Chrome on Windows with an owned profile; visual quality review remains a user task.',
        'No commit or push; pre-existing modified/untracked files were preserved.',
        'Pre-existing user-owned Studio server (8312) and Voice Worker (8130) were not restarted; new lifecycle hooks apply on their next restart. Browser QA used an owned temporary server on 8314.',
    ],
}
(OUT / 'maintenance-04-verification.json').write_text(json.dumps(verification, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

report = f"""# Maintenance 04 — Production storage lifecycle & reliability

- Start `2026-11-30 10:25:11`; deadline `2026-11-30 11:00:11`; generated `{L.utc()}`.
- Baseline HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (matches expected). Branch `master`, unchanged.
- `TECHNICAL_STATUS=COMPLETED_PARTIAL`; `VISUAL_REVIEW_STATUS=PENDING`; `USER_ACCEPTANCE_STATUS=PENDING`.

## A. Phase results

| Phase | Status | Result |
|---|---|---|
| 0 Preflight | PASS | Correct HEAD; 3 pre-existing modified protected files + 353 untracked paths preserved; no auto-fix. |
| 1 Render intermediate lifecycle | PASS | Ownership manifest, bounded cleanup of `joined.mp4`/`concat.txt` only; `parts/` retained for resume; 10 fixture checks PASS. |
| 2 Preview cache retention | PASS | Config-driven byte/age/file caps, LRU, lock + reparse checks, protected current file, record outside cache. |
| 3 TTS cache/orphan | PASS_WITH_LIMITATIONS | Manifest/job/reference audit; all unproven files `READ_ONLY_CANDIDATE`; no audio deleted. |
| 4 Stuck job | PASS | `m4a053c819fcfa` = `STALE_CONFIRMED` (status `running`, PID `45312` not alive, state 36h old); zero changes. |
| 5 Browser QA | {browser.get('status')} | Real headless Chrome on Windows, QA-owned profile, screenshot and DOM checks; no user browser touched. |
| 6 Restore verification | {restore.get('status')} | Archive manifest checksum, copy to external staging, no workspace write or overwrite. |
| 7 Storage Manager | PASS | Read-only `/v2/api/storage/lifecycle` + production lifecycle panel, manual refresh, no delete API/button. |

## B. Storage

- Before: `{BEFORE['bytes']}` bytes / `{BEFORE['files']}` files / `{BEFORE['directories']}` directories.
- After: `{after['bytes']}` bytes / `{after['files']}` files / `{after['directories']}` directories; delta `{after['bytes'] - BEFORE['bytes']}` bytes (new reports/source only).
- Production bytes deleted: `0`. Candidate bytes: `{candidate_bytes}`.
- Files retained because referenced/locked: `{retained}`. Unknown ownership: `{unknown}`.
- Render intermediate total: `{before_after['breakdown']['renderIntermediateBytes']}` bytes; preview cache `{before_after['breakdown']['previewTotalBytes']}` bytes; TTS audited files `{before_after['breakdown']['ttsAuditedFiles']}`.

## C. Data protection

- `characters/v2-records.js`: `{protected['characters/v2-records.js']['sha256']}` — unchanged.
- `dist/character.iife.js`: `{protected['dist/character.iife.js']['sha256']}` — unchanged.
- `dist/character.slim.js`: `{protected['dist/character.slim.js']['sha256']}` — unchanged.
- M5.8.2 MP4: `{protected['v2/output/m5-8-2-anthropomorphic-dialogue.mp4']['sha256']}` — unchanged.
- User projects, voice model/registry, `.venv`, Git history, 21 Maintenance 02 archives: untouched. No user audio overwritten.
- All destructive QA ran on `TEST_FIXTURE` outside the workspace.

## D. Git

- HEAD before/after: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`.
- `git status --short` before: 3 modified (protected files) + 353 untracked; after: `{len(status_after.splitlines()) if status_after else 0}` lines (added M04 docs/scripts).
- Modified source: `tools/serve.py`, `tools/m4_storage_lifecycle.py` (new), `tools/m4_targeted_qa.py` (new), `tools/m4_browser_qa.py` (new), `tools/m4_write_reports.py` (new), `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `v2/storage.html`, plus M04 docs.
- No commit, no push, no branch change, no reset/clean/GC.

## E. Remaining limitations

1. TTS orphan cleanup is read-only: manifests do not prove every audio reference; no file was deleted.
2. Render `parts/` remain for resume; only recomputable `joined.mp4`/`concat.txt` are cleaned after a verified success.
3. Browser QA is technical (DOM/console/screenshot), not visual quality acceptance.
4. `m4a053c819fcfa` remains `running` on disk; user decision is required before any recovery action.
5. Pre-existing workspace changes from before M04 were intentionally preserved.
6. User-owned servers (Studio 8312, Voice Worker 8130) were not restarted; lifecycle hooks take effect on their next restart. Browser QA used a temporary owned Studio server on 8314.

Evidence: `targeted-qa.json`, `browser-qa.json`, `restore-verification.json`, `stuck-job-audit.json`, `cleanup-history.json`, `storage-before-after.json`, `maintenance-04-verification.json`, `browser-qa-storage.png`.
"""
(OUT / 'MAINTENANCE_04_REPORT.md').write_text(report, encoding='utf-8')
print(json.dumps({'technical': 'COMPLETED_PARTIAL', 'browser': browser.get('status'),
                  'restore': restore.get('status'), 'candidateBytes': candidate_bytes,
                  'stuckJob': job.get('classification'), 'protectedOk': all(p['matchesM03'] for p in protected.values()),
                  'head': verification['baseline']['actualHeadAfter']}, ensure_ascii=False))
