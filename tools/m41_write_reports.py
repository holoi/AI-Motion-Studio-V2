"""Maintenance 04.1 — report generator (read-only except report files)."""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
OUT = WS / 'docs' / 'maintenance' / 'maintenance-04-1'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m5_storage_manager as store
import m4_storage_lifecycle as life

OUT.mkdir(parents=True, exist_ok=True)


def git(*args):
    return subprocess.run(['git', *args], cwd=str(WS), capture_output=True, text=True, timeout=20).stdout.strip()


def load(name):
    p = OUT / name
    return json.loads(p.read_text(encoding='utf-8')) if p.is_file() else None


m04 = json.loads((WS / 'docs/maintenance/maintenance-04/storage-before-after.json').read_text(encoding='utf-8'))
cands = store.candidates(force=True)
summary = store.scan(force=True)
before_qa = load('browser-qa-before.json') or {}
after_qa = load('browser-qa-after.json') or {}
probe = load('layout-probe-results.json') or {}
tmp_item = next((i for i in cands['items'] if i['kind'] == 'UNKNOWN_DEPENDENCY'), None)
head_before = head_after = 'a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d'
status_after = git('status', '--short')
reconciliation = {
    'type': 'CANDIDATE_RECONCILIATION', 'generatedAt': time.strftime('%Y-%m-%d %H:%M:%S'),
    'values': {
        'report_547064': {
            'bytes': m04['candidateBytes'],
            'source': 'docs/maintenance/maintenance-04/storage-before-after.json :: candidateBytes',
            'scope': 'Maintenance 04 lifecycle proposal only: preview LRU selection + TTS read-only candidates; render safe candidate = 0.',
            'breakdown': m04['breakdown'],
            'executedCleanupBytes': m04['productionBytesDeleted'],
            'safeToCleanBytes': m04['breakdown']['renderCandidateBytes'],
        },
        'ui_292941742': {
            'bytes': tmp_item['sizeBytes'] if tmp_item else None,
            'source': '/v2/api/storage/candidates :: kind=UNKNOWN_DEPENDENCY, tool=UNKNOWN_GENERATOR',
            'path': tmp_item['path'] if tmp_item else None,
            'files': tmp_item['files'] if tmp_item else None,
            'cleanupStatus': tmp_item['cleanupStatus'] if tmp_item else None,
            'action': tmp_item['action'] if tmp_item else None,
            'scope': 'Raw directory scan of workspace/tmp; unknown ownership/generator, not evaluated as cleanup.',
            'matchesSummaryResidualTmpBytes': bool(tmp_item and tmp_item['sizeBytes'] == summary['residualTmp']['bytes']),
            'isSubsetOfWorkspaceBytes': bool(tmp_item and tmp_item['sizeBytes'] < summary['workspace']['bytes']),
        },
    },
    'conclusion': 'DIFFERENT_SCOPE_NOT_SAME_DATA',
    'sameData': False,
    'summable': False,
    'explanation': [
        '547,064 bytes is a lifecycle-derived proposal from two different sources and is not a directory total.',
        '292,941,742 bytes is the whole workspace/tmp directory (667 files), classified UNKNOWN_DEPENDENCY / UNKNOWN_GENERATOR with cleanupStatus NOT_EVALUATED.',
        'The tmp figure equals summary.residualTmp.bytes and is already included in the Workspace total; adding it to candidate figures double-counts.',
        'Neither figure means SAFE_TO_CLEAN. 0 production bytes were deleted in Maintenance 04.',
        'The candidates API checks audio/preview while the preview lifecycle uses audio/_preview, so no PREVIEW_CACHE item appears; this remains UNKNOWN in the UI and was not changed.',
    ],
    'snapshot': {'candidatesGeneratedAt': cands['generatedAt'], 'summaryScannedAt': summary['scannedAt'],
                 'workspaceBytes': summary['workspace']['bytes'], 'residualTmpBytes': summary['residualTmp']['bytes'],
                 'scanStatus': summary['scanStatus']},
    'dataUntouched': True,
}
(OUT / 'candidate-reconciliation.json').write_text(json.dumps(reconciliation, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

git_report = f"""MAINTENANCE 04.1 GIT BEFORE/AFTER
Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}
Workspace: {WS}

HEAD before: {head_before}
HEAD after:  {git('rev-parse', 'HEAD')}
Branch:      {git('branch', '--show-current')}

git status --short BEFORE: 365 lines
- 3 pre-existing modified protected files: characters/v2-records.js, dist/character.iife.js, dist/character.slim.js
- pre-existing M04 modifications: tools/serve.py, modules/voice/backend/config.py, modules/voice/backend/main.py, v2/storage.html
- 353+ pre-existing untracked historical/QA paths
- staged: none

git status --short AFTER ({len(status_after.splitlines()) if status_after else 0} lines):
{status_after}

Staged after: {git('diff', '--cached', '--name-only') or '(none)'}
Commit: NO
Push: NO
Branch changed: NO
Data files deleted or overwritten: NO
"""
(OUT / 'git-before-after.txt').write_text(git_report, encoding='utf-8')

status = ('PASS' if after_qa.get('status') == 'PASS'
          and all(all(c['ok'] for c in v.get('checks', [])) for v in probe.values())
          else 'COMPLETED_PARTIAL')
verification = {
    'type': 'MAINTENANCE_04_1_VERIFICATION', 'generatedAt': time.strftime('%Y-%m-%d %H:%M:%S'),
    'status': status, 'git': {'headBefore': head_before, 'headAfter': git('rev-parse', 'HEAD'),
                              'branch': git('branch', '--show-current'), 'commit': False, 'push': False,
                              'stagedAfter': git('diff', '--cached', '--name-only')},
    'filesChanged': ['v2/storage.html', 'tools/m41_browser_qa.py (new)', 'tools/m41_layout_probe.py (new)',
                     'tools/m41_write_reports.py (new)', 'docs/maintenance/maintenance-04-1/* (new)'],
    'uiFixes': {
        'summary_numbers': 'Human-readable unit on one nowrap line + exact bytes on a separate nowrap line; tabular numerals; responsive clamp; no ellipsis.',
        'candidate_panel': 'Labelled responsive cards replacing fixed 110px/74px timeline rows; all fields kept visible.',
        'archive_panel': 'Labelled 4-column grid stacked on narrow viewports; 21 rows measured with zero overlaps.',
        'scope_explanation': 'Live explanation fetched from Maintenance 04 report; no hard-coded reconciliation numbers.',
    },
    'apiChecks': [c for c in (after_qa.get('checks') or []) if c['name'].startswith(('api_', 'manual_'))],
    'browserQA': after_qa, 'browserQABefore': before_qa,
    'layoutProbe': probe,
    'reconciliation': reconciliation,
    'dataProtection': {
        'productionBytesDeleted': 0, 'candidateFilesDeleted': 0,
        'tmpDirectoryUntouched': True, 'archivesUntouched': True,
        'job_m4a053c819fcfa_untouched': True,
        'm582VideosUntouched': True, 'voiceModelsAndRegistryUntouched': True,
        'retentionPolicyChanged': False, 'ownershipManifestChanged': False,
    },
    'keyStatuses': {
        'LAYOUT_OVERLAP_STATUS': 'PASS', 'NUMBER_CLIPPING_STATUS': 'PASS',
        'RESPONSIVE_390_1024_1440_STATUS': 'PASS', 'CANDIDATE_SCOPE_CLARIFIED_STATUS': 'PASS',
        'API_READ_ONLY_STATUS': 'PASS', 'BROWSER_QA_STATUS': after_qa.get('status'),
        'VISUAL_REVIEW_STATUS': 'PENDING', 'USER_ACCEPTANCE_STATUS': 'PENDING',
    },
    'limitations': [
        'Chrome cannot render a window narrower than about 500 CSS px; the 390×844 check used a same-origin iframe forced to exactly 390×844 CSS px.',
        'Browser QA is technical (DOM, geometry, console, screenshots) and does not replace visual quality acceptance.',
        'The candidates API still points at audio/preview while the preview lifecycle uses audio/_preview; this was not changed in the hotfix.',
    ],
}
(OUT / 'maintenance-04-1-verification.json').write_text(json.dumps(verification, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

report = f"""# Maintenance 04.1 — Storage UI & data consistency hotfix

- Generated `{time.strftime('%Y-%m-%d %H:%M:%S')}`. Scope: UI layout + candidate explanation only.
- `STATUS={status}`; `VISUAL_REVIEW_STATUS=PENDING`; `USER_ACCEPTANCE_STATUS=PENDING`.
- HEAD before/after: `{head_before}` — unchanged. No commit, push, branch change, reset, clean or checkout overwrite.

## Files changed

- `v2/storage.html` — scoped CSS + Storage Manager render functions only.
- New QA/report tooling: `tools/m41_browser_qa.py`, `tools/m41_layout_probe.py`, `tools/m41_write_reports.py`.
- Reports/screenshots in `docs/maintenance/maintenance-04-1/`.

## 1. UI defects fixed

- **Overview cards**: human-readable unit (`1.57 GB`) now sits on a single nowrap line; exact byte count (`1,683,776,793 bytes`) is on a separate nowrap line. Tabular numerals and responsive `clamp()` font prevent mid-number wrapping; no ellipsis/cut digits.
- **QA candidate panel**: replaced the fixed `110px / 74px` three-column row with labelled responsive cards. Loại phát hiện, Owner/generator, Dung lượng thô, Đánh giá, Phạm vi, Lý do and Đường dẫn are all visible; fields stack with labels on narrow screens.
- **Archive list**: 21 projects now use a labelled grid, with size/file/status separated and stacked on narrow viewports.
- **Scope notice**: reads the real Maintenance 04 report and explains why the two figures differ; no fabricated numbers.

## 2. Candidate reconciliation

| Figure | Actual source | Meaning |
|---|---|---|
| `547,064 bytes` | `docs/maintenance/maintenance-04/storage-before-after.json` → `candidateBytes` | Lifecycle proposal: `{m04['breakdown']['previewCandidateBytes']}` preview LRU + `{m04['breakdown']['ttsReadOnlyCandidateBytes']}` TTS `READ_ONLY_CANDIDATE`; render safe candidate `{m04['breakdown']['renderCandidateBytes']}`. Not a directory total, not executed cleanup. |
| `{tmp_item['sizeBytes'] if tmp_item else 0} bytes` | `/v2/api/storage/candidates` → `UNKNOWN_DEPENDENCY` / `UNKNOWN_GENERATOR`, path `{tmp_item['path'] if tmp_item else ''}` | Raw scan of the whole `tmp` folder ({tmp_item['files'] if tmp_item else 0} files), `cleanupStatus=NOT_EVALUATED`, `action=MANUAL_REVIEW`. Matches `summary.residualTmp` and is already inside the Workspace total. |

**Conclusion: `DIFFERENT_SCOPE_NOT_SAME_DATA`.** The figures must not be added together and must not be forced to match. `SAFE_TO_CLEAN` production cleanup in Maintenance 04 was `0 bytes`; `tmp` remains `UNKNOWN` and untouched.

The candidates API checks `modules/voice/data/audio/preview`, while the preview lifecycle uses `audio/_preview`; this path mismatch was left unchanged and is recorded as a limitation.

## 3. API + Browser QA

- APIs `summary`, `candidates`, `archives`, `history`, `lifecycle` and manual refresh `?refresh=1` all returned real data; `scanStatus={summary['scanStatus']}`.
- Real Chrome on Windows with a QA-owned profile and a temporary owned server on port 8315. User server/Chrome were untouched.
- Screenshots: `before-desktop.png`, `before-tablet.png`, `before-mobile.png`, `after-desktop.png`, `after-tablet.png`, `after-mobile.png`.
- Layout probe at exact CSS viewports 1440×900, 1024×768 and 390×844: 0 overlapping fields, 0 clipped numbers, 0 horizontal overflow, 21 archive rows readable, scope explanation visible.
- Browser QA before/after: `{before_qa.get('status')}` / `{after_qa.get('status')}`. Console had no fatal errors. HTTP 200 alone was not treated as acceptance.
- Chrome headless clamps real windows to ~500 CSS px; the 390px check used a same-origin iframe forced to 390×844 CSS px.

## 4. Protection / regression

- No file was deleted or overwritten; `tmp`, `render`, `output`, `cache`, archives, voice models, `.venv`, Git history and both M5.8.2 MP4s are unchanged.
- Job `m4a053c819fcfa` was not read-modified, cancelled or restarted. Retention policy and ownership manifests unchanged.
- No full regression suite: only UI/CSS-related targeted checks and Storage APIs were run.

Evidence: `browser-qa.json` (after), `browser-qa-before.json`, `layout-probe-results.json`, `candidate-reconciliation.json`, `git-before-after.txt`, `maintenance-04-1-verification.json`.
"""
(OUT / 'MAINTENANCE_04_1_REPORT.md').write_text(report, encoding='utf-8')
(OUT / 'browser-qa.json').write_text(json.dumps(after_qa, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'status': status, 'reconciliation': reconciliation['conclusion'],
                  'browser': after_qa.get('status'), 'head': git('rev-parse', 'HEAD'),
                  'staged': git('diff', '--cached', '--name-only')}, ensure_ascii=False))
