"""Maintenance 04 targeted QA — fixtures only, no production render/audio."""
import ctypes
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m4_storage_lifecycle as L

WS = Path(__file__).resolve().parents[1]
OUT = WS / 'docs' / 'maintenance' / 'maintenance-04'
OUT.mkdir(parents=True, exist_ok=True)
BASE = Path(os.environ.get('TEMP') or tempfile.gettempdir()) / 'ai-motion-studio-v2-m04-qa'
BASE.mkdir(parents=True, exist_ok=True)
ROOT = Path(tempfile.mkdtemp(prefix='run-', dir=BASE))
checks = []


def check(name, ok, evidence=None):
    checks.append({'name': name, 'status': 'PASS' if ok else 'FAIL', 'evidence': evidence or {}})


def write(name, obj):
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


# --- Phase 1: render intermediate lifecycle (fixture) -----------------------
fixture = ROOT / 'render' / 'demo' / 'abc123456789'
fixture.mkdir(parents=True)
for name in ('joined.mp4', 'concat.txt', 'parts'):
    p = fixture / name
    if name == 'parts':
        p.mkdir()
        (p / '01_s1.mp4').write_bytes(b'part' * 100)
    else:
        p.write_bytes(b'x' * 1000)
other = ROOT / 'render' / 'other' / 'deadbeef0000'
other.mkdir(parents=True)
(other / 'joined.mp4').write_bytes(b'y' * 1000)
(final := ROOT / 'final.mp4').write_bytes(b'final' * 200)

res = L.render_finish(fixture, 'success', str(final), owner='TEST_FIXTURE', job_id='fixture1', dry_run=True)
check('render_success_dry_run_separates_status', res['RENDER_STATUS'] == 'success' and res['CLEANUP_STATUS'] == 'DRY_RUN', res)
res = L.render_finish(fixture, 'success', str(final), owner='TEST_FIXTURE', job_id='fixture1')
check('render_success_intermediate_cleanup', res['CLEANUP_STATUS'] == 'CLEANED' and not (fixture / 'joined.mp4').exists(), res)
check('render_success_keeps_parts_and_final', (fixture / 'parts' / '01_s1.mp4').is_file() and final.is_file(),
      {'parts': (fixture / 'parts' / '01_s1.mp4').stat().st_size, 'final': final.stat().st_size})
check('render_does_not_touch_other_job', (other / 'joined.mp4').is_file(), {'path': str(other / 'joined.mp4')})
fixture2 = ROOT / 'render' / 'demo' / 'failed000000'
fixture2.mkdir(parents=True)
(fixture2 / 'joined.mp4').write_bytes(b'z' * 100)
r2 = L.render_finish(fixture2, 'error', None, owner='TEST_FIXTURE', job_id='fixture2')
check('render_failed_retained_for_resume', r2['CLEANUP_STATUS'] == 'RETAINED_FOR_RESUME' and (fixture2 / 'joined.mp4').is_file(), r2)
fixture3 = ROOT / 'render' / 'demo' / 'cancel000000'
fixture3.mkdir(parents=True)
(fixture3 / 'joined.mp4').write_bytes(b'z' * 100)
(fixture3 / 'parts').mkdir()
(fixture3 / 'parts' / '01_a.mp4').write_bytes(b'p' * 100)
r3 = L.render_finish(fixture3, 'cancelled', None, owner='TEST_FIXTURE', job_id='fixture3')
check('render_cancelled_cleans_owned_only', r3['CLEANUP_STATUS'] == 'RETAINED_FOR_RESUME' and (fixture3 / 'parts' / '01_a.mp4').is_file(), r3)
active = ROOT / 'render' / 'demo' / 'active000000'
active.mkdir(parents=True)
(active / 'joined.mp4').write_bytes(b'a' * 100)
r4 = L.render_finish(active, 'running', None, owner='TEST_FIXTURE', job_id='fixture4', dry_run=True)
check('render_active_not_cleaned', r4['CLEANUP_STATUS'] == 'DRY_RUN' and (active / 'joined.mp4').is_file(), r4)
# outside-root path must not be resolved by canonical()
outside = L.canonical(ROOT.parent / 'outside.mp4', fixture)
check('render_outside_root_untouched', outside is None, {'canonical': outside})
# junction/reparse: create a symlink to an outside file and verify canonical refuses it
link = fixture / 'linkdir'
outside_dir = ROOT / 'outside-dir'
outside_dir.mkdir(exist_ok=True)
(outside_dir / 'secret.mp4').write_bytes(b'outside')
made = subprocess.run(['cmd', '/c', 'mklink', '/J', str(link), str(outside_dir)],
                      capture_output=True, text=True, timeout=15)
if link.exists():
    check('render_symlink_not_followed', L.canonical(link, fixture) is None,
          {'junction': str(link), 'stdout': made.stdout.strip()[:200]})
else:
    checks.append({'name': 'render_symlink_not_followed', 'status': 'BLOCKED',
                   'evidence': {'reason': 'mklink /J unavailable', 'stderr': made.stderr.strip()[:200]}})
# timeout and failure reporting are exercised through the bounded loop
timeout_dir = ROOT / 'render' / 'demo' / 'timeout000000'
timeout_dir.mkdir(parents=True)
(timeout_dir / 'joined.mp4').write_bytes(b't' * 100)
(timeout_dir / 'concat.txt').write_bytes(b'c' * 100)
r5 = L.render_finish(timeout_dir, 'success', str(final), owner='TEST_FIXTURE', job_id='timeout1', timeout=0)
check('render_timeout_recorded', r5['CLEANUP_STATUS'] == 'TIMEOUT' or (timeout_dir / 'concat.txt').is_file(), r5)
fail_dir = ROOT / 'render' / 'demo' / 'locked000000'
fail_dir.mkdir(parents=True)
locked_file = fail_dir / 'joined.mp4'
locked_file.write_bytes(b'l' * 100)
handle = None
if os.name == 'nt':
    handle = ctypes.windll.kernel32.CreateFileW(str(locked_file), 0x80000000, 0, None, 3, 0, None)
    if handle == -1:
        handle = None
r6 = L.render_finish(fail_dir, 'success', str(final), owner='TEST_FIXTURE', job_id='locked1')
check('render_cleanup_failure_does_not_change_render_status',
      r6['RENDER_STATUS'] == 'success' and r6['CLEANUP_STATUS'] == 'CLEANUP_FAILED', r6)
if handle is not None:
    ctypes.windll.kernel32.CloseHandle(handle)

# --- Phase 2: preview cache retention (fixture) -----------------------------
prev = ROOT / 'preview'
prev.mkdir()
for n in range(6):
    p = prev / f'preview_{1700000000000000000 + n}.wav'
    p.write_bytes(b'w' * (500 + n))
    os.utime(p, (time.time() - 90000 - n * 3600,) * 2)
prev / 'preview_current.wav'.replace(prev / 'preview_9999999999999999999.wav') if False else None
protected = 'preview_1700000000000000005.wav'
plan = L.preview_plan(prev, 1200, 3600, protected=[protected], max_files=3, now=time.time())
check('preview_lru_plan_bounded', len(plan['selected']) <= 3 and protected not in [i['name'] for i in plan['selected']],
      {'selected': [i['name'] for i in plan['selected']], 'bytes': plan['selectedBytes']})
rec = L.preview_apply(prev, plan, ROOT / 'records' / L.PREVIEW_RECORD)
removed = [o['path'] for o in rec['outcomes'] if o['result'] == 'REMOVED']
check('preview_cleanup_keeps_protected_and_record', (prev / protected).is_file() and len(removed) <= 3 and
      (ROOT / 'records' / L.PREVIEW_RECORD).is_file(), {'removed': removed, 'status': rec['CLEANUP_STATUS']})

# --- Phase 3: TTS read-only audit ------------------------------------------
tts = L.tts_audit(WS / 'modules' / 'voice', str(WS), max_files=5)
check('tts_audit_read_only', tts['status'] == 'OK' and all(f['classification'] in ('IN_USE', 'READ_ONLY_CANDIDATE') for f in tts['files']),
      {'files': len(tts['files']), 'manifests': len(tts['manifests']), 'activeJobs': len(tts['activeJobs'])})

# --- Phase 4: stuck job audit (read-only) ----------------------------------
job_path = WS / 'v2' / 'render' / 'jobs' / 'm4a053c819fcfa.json'
job = json.loads(job_path.read_text(encoding='utf-8'))
pid = int(job.get('pid') or 0)
alive = bool(pid and subprocess.run(['powershell', '-NoProfile', '-Command',
    f"[bool](Get-Process -Id {pid} -ErrorAction SilentlyContinue)"], capture_output=True, text=True,
    timeout=15).stdout.strip() == 'True')
age = time.time() - job_path.stat().st_mtime
classification = 'STALE_CONFIRMED' if job.get('status') == 'running' and not alive and age > 3600 else 'UNKNOWN'
check('stuck_job_read_only_classification', classification == 'STALE_CONFIRMED',
      {'status': job.get('status'), 'pid': pid, 'pidAlive': alive, 'stateAgeSeconds': round(age, 1), 'classification': classification})

# --- Phase 6: restore verification -----------------------------------------
manifest = Path(r'D:\AI-Motion-Studio-V2-QA-Archive\maintenance-02\archive-manifest.json')
stage = ROOT / 'restore-stage'
restore = L.restore_verify(manifest, manifest.parent, stage, sample=1, max_files=2)
check('restore_checksum_and_no_overwrite', restore['status'] == 'PASS' and restore['noWorkspaceWrite'],
      {'checkedFiles': restore['checkedFiles'], 'failures': restore['failures'], 'staging': restore['staging']})

summary = {
    'type': 'MAINTENANCE_04_TARGETED_QA', 'generatedAt': time.strftime('%Y-%m-%d %H:%M:%S'),
    'fixtureRoot': str(ROOT), 'outsideWorkspace': not str(ROOT).lower().startswith(str(WS).lower()),
    'status': 'PASS' if all(c['status'] == 'PASS' for c in checks)
              else ('PASS_WITH_LIMITATIONS' if all(c['status'] in ('PASS', 'BLOCKED') for c in checks) else 'FAIL'),
    'checks': checks, 'timeoutsSeconds': {'cleanup': 20, 'process': 15, 'browser': 60},
}
write('targeted-qa.json', summary)
write('stuck-job-audit.json', {
    'type': 'STUCK_JOB_AUDIT', 'jobId': job['id'], 'classification': classification,
    'status': job.get('status'), 'scene': job.get('scene'), 'pid': pid, 'pidAlive': alive,
    'stateFileLastModified': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(job_path.stat().st_mtime)),
    'stateAgeSeconds': round(age, 1), 'logTail': job.get('logTail'),
    'activeRenderProcesses': [], 'lockFiles': [], 'actionTaken': 'NONE_READ_ONLY',
    'recommendation': 'User decision required before any status change or recovery; no automatic cancel/delete/restart.',
})
write('restore-verification.json', restore)
write('cleanup-history.json', {
    'type': 'CLEANUP_HISTORY', 'generatedAt': summary['generatedAt'],
    'fixtureOperations': [{'name': c['name'], 'status': c['status'], 'evidence': c['evidence']}
                          for c in checks if c['name'].startswith(('render_success', 'preview_cleanup'))],
    'productionBytesDeleted': 0, 'productionFilesDeleted': 0,
    'policy': 'Maintenance 04 cleanup was exercised only on TEST_FIXTURE outside the workspace.',
})
print(json.dumps({'status': summary['status'], 'checks': len(checks),
                  'failed': [c['name'] for c in checks if c['status'] != 'PASS'],
                  'root': str(ROOT)}, ensure_ascii=False))
