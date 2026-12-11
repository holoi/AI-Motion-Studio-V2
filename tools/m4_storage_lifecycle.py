"""Maintenance 04 — production storage lifecycle helpers.

Scope guards (all operations):
  * workspace-owned paths only, canonicalized and re-checked;
  * explicit ownership manifest for every destructive operation;
  * no symlink / junction / reparse traversal, no wildcards outside a root;
  * bounded file count and bounded time budget, one retry at most;
  * RENDER_STATUS and CLEANUP_STATUS are always reported separately.

Read-only audits never delete anything.
"""

import ctypes
import hashlib
import json
import os
import shutil
import stat
import time
from pathlib import Path

MANIFEST_NAME = 'm4-cleanup-manifest.json'
RECORD_NAME = 'm4-cleanup-record.json'
PREVIEW_RECORD = 'm4-preview-cleanup-record.json'
MAX_FILES = 50
TIMEOUT_SECONDS = 20
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
OPEN_EXISTING = 3
FILE_FLAG_NO_FOLLOW = 0x00200000
INVALID_HANDLE = -1


def utc():
    return time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def canonical(path, root):
    """Return resolved path only when it stays inside root; else None."""
    try:
        root_r = Path(root).resolve(strict=True)
        p = Path(path)
        if p.is_symlink():
            return None
        if os.name == 'nt' and p.exists():
            attrs = ctypes.windll.kernel32.GetFileAttributesW(str(p))
            if attrs != INVALID_HANDLE and attrs & 0x00000400:  # REPARSE_POINT
                return None
        p_r = p.resolve(strict=False)
        if os.name == 'nt':
            import ntpath
            common = ntpath.commonpath([str(root_r).lower(), str(p_r).lower()])
            inside = common == str(root_r).lower()
        else:
            inside = os.path.commonpath([str(root_r), str(p_r)]) == str(root_r)
        return p_r if inside and p_r != root_r else None
    except (OSError, ValueError):
        return None


def is_locked(path):
    """Windows: a file opened without FILE_SHARE_DELETE is in use."""
    if os.name != 'nt':
        return False
    handle = ctypes.windll.kernel32.CreateFileW(
        str(path), 0, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, FILE_FLAG_NO_FOLLOW, None)
    if handle == INVALID_HANDLE:
        return True
    ctypes.windll.kernel32.CloseHandle(handle)
    return False


def _write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    target = path.with_suffix(path.suffix + '.tmp')
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(target, path)


def _safe_remove(path, root, manifest):
    target = canonical(path, root)
    if target is None or not target.is_file() or target.is_symlink():
        return 'SKIPPED_OUTSIDE_ROOT_OR_NOT_REGULAR'
    rel = target.relative_to(Path(root).resolve()).as_posix()
    if rel not in manifest.get('paths', []):
        return 'SKIPPED_NOT_OWNED'
    if is_locked(target):
        return 'IN_USE'
    try:
        target.unlink()
        return 'REMOVED'
    except OSError:
        return 'FAILED'


# ---------------------------------------------------------------------------
# Phase 1 — Render intermediate lifecycle
# ---------------------------------------------------------------------------

RENDER_INTERMEDIATES = ('joined.mp4', 'concat.txt')


def render_finish(out_dir, render_status, final_output=None, owner=None, job_id=None,
                  dry_run=False, max_files=MAX_FILES, timeout=TIMEOUT_SECONDS):
    """Classify and clean only joined.mp4 / concat.txt owned by a finished job.

    Scene `parts/` are deliberately retained: render_project() reuses them for
    incremental resume and failed/cancelled recovery. Final MP4 is never touched.
    """
    root = Path(out_dir).resolve()
    started = time.time()
    owned = []
    if root.is_dir() and render_status in ('success', 'done', 'CLEANED'):
        for name in RENDER_INTERMEDIATES:
            p = canonical(root / name, root)
            if p is not None and p.is_file() and not p.is_symlink():
                owned.append(name)
    manifest = {
        'schema': 'm4-render-cleanup-v1', 'createdAt': utc(),
        'owner': owner or 'director_render_worker', 'jobId': job_id,
        'root': str(root), 'renderStatus': render_status,
        'finalOutput': final_output,
        'paths': owned[:max_files],
        'policy': 'joined.mp4 and concat.txt are recomputed on every render; parts/ are kept for resume; final output is never deleted.',
    }
    _write_json(root / MANIFEST_NAME, manifest)
    outcomes = []
    if dry_run or render_status not in ('success', 'done', 'CLEANED') or not final_output:
        status = 'DRY_RUN' if dry_run else 'RETAINED_FOR_RESUME'
    else:
        for name in manifest['paths']:
            outcomes.append({'path': name, 'result': _safe_remove(root / name, root, manifest)})
            if time.time() - started > timeout:
                status = 'TIMEOUT'
                break
        else:
            status = 'CLEANED' if outcomes and all(o['result'] == 'REMOVED' for o in outcomes) else 'CLEANUP_FAILED'
    result = {
        'RENDER_STATUS': render_status, 'CLEANUP_STATUS': status,
        'manifest': str(root / MANIFEST_NAME), 'outcomes': outcomes,
        'files': len(owned), 'elapsedSeconds': round(time.time() - started, 3),
        'reason': 'final output must exist before cleanup' if not final_output and status != 'DRY_RUN' else '',
    }
    _write_json(root / RECORD_NAME, result)
    return result


def render_finish_for_job(workspace, ident, status, job, dry_run=False):
    """Resolve the job's render directory from its fingerprint; never guess outside workspace."""
    ws = Path(workspace).resolve()
    direct = canonical(ws / 'v2' / 'render' / 'director' / str(ident), ws)
    if direct is None or not direct.is_dir():
        return {'RENDER_STATUS': status, 'CLEANUP_STATUS': 'NOT_RUN', 'reason': 'render root missing'}
    mark = str(job.get('fingerprint') or '')
    candidates = [direct / mark[:12]] if mark and len(mark) >= 12 else []
    candidates += sorted((p for p in direct.iterdir() if p.is_dir()), key=lambda p: p.stat().st_mtime, reverse=True)
    out_dir = next((p for p in candidates if p.is_dir()), None)
    if out_dir is None:
        return {'RENDER_STATUS': status, 'CLEANUP_STATUS': 'NOT_RUN', 'reason': 'no render directory'}
    final = job.get('output') if status in ('done', 'success') else None
    if final and not str(final).startswith('/'):
        final_path = canonical(ws / str(final), ws)
        if final_path is None or not final_path.is_file():
            final = None
    return render_finish(out_dir, status, final, owner='director_render_worker',
                         job_id=job.get('id'), dry_run=dry_run)


def process_alive(pid):
    if not pid:
        return False
    if os.name != 'nt':
        try:
            os.kill(int(pid), 0)
            return True
        except OSError:
            return False
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))
    if not handle:
        return False
    ctypes.windll.kernel32.CloseHandle(handle)
    return True


def audit_jobs(workspace):
    """Read-only job state review; never cancels or rewrites a job."""
    ws = Path(workspace).resolve()
    jobs_dir = ws / 'v2' / 'render' / 'jobs'
    rows = []
    if jobs_dir.is_dir():
        now = time.time()
        for path in sorted(jobs_dir.glob('*.json')):
            try:
                job = json.loads(path.read_text(encoding='utf-8'))
            except (OSError, ValueError):
                continue
            if job.get('status') not in ('queued', 'running'):
                continue
            age = now - path.stat().st_mtime
            alive = process_alive(job.get('pid'))
            classification = ('ACTIVE_CONFIRMED' if alive else
                              'STALE_CONFIRMED' if age > 3600 else 'UNKNOWN')
            rows.append({'id': job.get('id'), 'scene': job.get('scene'),
                         'status': job.get('status'), 'pid': job.get('pid'),
                         'pidAlive': alive, 'stateAgeSeconds': round(age, 1),
                         'classification': classification,
                         'actionTaken': 'NONE_READ_ONLY'})
    return {'status': 'OK', 'scannedAt': utc(), 'count': len(rows), 'items': rows}


def audit_render(workspace):
    """Read-only classification of render intermediates for Storage Manager."""
    ws = Path(workspace).resolve()
    root = ws / 'v2' / 'render' / 'director'
    rows = []
    if root.is_dir():
        for project in sorted(root.iterdir()):
            if not project.is_dir():
                continue
            for revision in sorted(project.iterdir()):
                if not revision.is_dir():
                    continue
                files = [p for p in revision.iterdir() if p.is_file()]
                parts = revision / 'parts'
                part_files = [p for p in parts.iterdir() if p.is_file()] if parts.is_dir() else []
                rows.append({
                    'project': project.name, 'revision': revision.name,
                    'path': revision.relative_to(ws).as_posix(),
                    'intermediateBytes': sum(p.stat().st_size for p in files) + sum(p.stat().st_size for p in part_files),
                    'intermediateFiles': len(files) + len(part_files),
                    'hasCleanupManifest': (revision / MANIFEST_NAME).is_file(),
                    'classification': 'IN_USE' if not (revision / MANIFEST_NAME).is_file() else 'SAFE_TO_CLEAN',
                    'note': 'parts/ retained for resume; joined.mp4/concat.txt managed only through an ownership manifest.',
                })
    return {'status': 'OK', 'count': len(rows), 'items': rows}


# ---------------------------------------------------------------------------
# Phase 2 — Preview cache retention
# ---------------------------------------------------------------------------

def preview_plan(root, max_bytes, max_age_seconds, protected=None, max_files=MAX_FILES, now=None):
    """LRU plan for voice preview WAVs; read-only, conservative."""
    root_p = Path(root).resolve()
    protected = {Path(p).name for p in (protected or [])}
    now = now or time.time()
    files = []
    if root_p.is_dir():
        for entry in root_p.iterdir():
            if not entry.name.startswith('preview_') or not entry.name.endswith('.wav'):
                continue
            target = canonical(entry, root_p)
            if target is None or not target.is_file() or target.is_symlink() or entry.name in protected:
                continue
            age = now - entry.stat().st_mtime
            if age < max_age_seconds:
                continue
            files.append({'name': entry.name, 'bytes': entry.stat().st_size,
                          'ageSeconds': round(age, 1), 'path': str(entry),
                          'classification': 'IN_USE' if is_locked(entry) else 'SAFE_TO_CLEAN'})
    files.sort(key=lambda f: f['ageSeconds'], reverse=True)
    total = sum(f['bytes'] for f in files)
    excess = max(0, total - max_bytes)
    selected, freed = [], 0
    for item in files:
        if len(selected) >= max_files:
            break
        if item['classification'] == 'SAFE_TO_CLEAN' and (excess > 0 or len(selected) < max_files):
            selected.append(item)
            freed += item['bytes']
            excess -= item['bytes']
            if excess <= 0 and max_bytes > 0:
                break
    return {'status': 'OK', 'root': str(root_p), 'maxBytes': max_bytes,
            'maxAgeSeconds': max_age_seconds, 'totalBytes': total,
            'selected': selected, 'selectedBytes': freed,
            'retained': [f for f in files if f not in selected]}


def preview_apply(root, plan, record_path, max_files=MAX_FILES, timeout=TIMEOUT_SECONDS):
    """Execute a bounded preview plan; every removal is re-validated and recorded."""
    root_p = Path(root).resolve()
    started = time.time()
    manifest = {'schema': 'm4-preview-cleanup-v1', 'createdAt': utc(), 'root': str(root_p),
                'owner': 'voice_preview_retention',
                'paths': [i['name'] for i in plan['selected'][:max_files]]}
    outcomes = []
    for name in manifest['paths']:
        outcomes.append({'path': name, 'result': _safe_remove(root_p / name, root_p, manifest)})
        if time.time() - started > timeout:
            break
    record = {'RENDER_STATUS': 'NOT_APPLICABLE',
              'CLEANUP_STATUS': 'CLEANED' if outcomes and all(o['result'] == 'REMOVED' for o in outcomes)
              else ('NOT_RUN' if not outcomes else 'CLEANUP_FAILED'),
              'outcomes': outcomes, 'plan': plan, 'appliedAt': utc()}
    _write_json(Path(record_path), record)
    return record


# ---------------------------------------------------------------------------
# Phase 3 — TTS orphan detection (read-only)
# ---------------------------------------------------------------------------

def tts_audit(voice_root, workspace, max_files=MAX_FILES):
    voice = Path(voice_root).resolve()
    ws = Path(workspace).resolve()
    audio = voice / 'data' / 'audio'
    references = set()
    manifests = []
    if audio.is_dir():
        for manifest in audio.glob('*/tts_task_manifest.json'):
            try:
                data = json.loads(manifest.read_text(encoding='utf-8'))
            except (OSError, ValueError):
                manifests.append({'manifest': str(manifest), 'status': 'ERROR'})
                continue
            text = json.dumps(data, ensure_ascii=False)
            manifests.append({'manifest': str(manifest), 'status': 'OK',
                              'taskId': data.get('task_id') or manifest.parent.name,
                              'chunks': len(data.get('chunks') or [])})
            for token in __import__('re').findall(r'[0-9a-f]{12}/[A-Za-z0-9_.-]+\.wav', text):
                references.add(token)
            references.add(manifest.parent.name)
    # Active jobs and project data are references we must not infer past.
    jobs = ws / 'v2' / 'render' / 'jobs'
    active_jobs = []
    if jobs.is_dir():
        for jf in jobs.glob('*.json'):
            try:
                jd = json.loads(jf.read_text(encoding='utf-8'))
            except (OSError, ValueError):
                continue
            if jd.get('status') in ('queued', 'running'):
                active_jobs.append({'id': jd.get('id'), 'scene': jd.get('scene')})
    candidates, counted = [], 0
    if audio.is_dir():
        for wav in sorted(audio.glob('*/*.wav')):
            if counted >= max_files:
                break
            counted += 1
            rel = wav.relative_to(audio).as_posix()
            owner = rel.split('/')[0]
            in_source_area = owner in references or any(owner in str(j) for j in active_jobs)
            candidates.append({'path': wav.relative_to(ws).as_posix() if canonical(wav, ws) else str(wav),
                               'bytes': wav.stat().st_size,
                               'classification': 'IN_USE' if in_source_area else 'READ_ONLY_CANDIDATE',
                               'reason': 'manifest/job reference or source-audio area' if in_source_area
                               else 'no manifest reference found; no deletion performed'})
    return {'status': 'OK', 'scanStatus': 'OK', 'scannedAt': utc(),
            'manifests': manifests[:max_files], 'activeJobs': active_jobs,
            'files': candidates, 'policy': 'Read-only orphan detection only; no audio file is deleted.'}


# ---------------------------------------------------------------------------
# Phase 6 — Restore verification (staging outside workspace)
# ---------------------------------------------------------------------------

def restore_verify(manifest_path, archive_root, staging, sample=2, max_files=MAX_FILES):
    manifest = json.loads(Path(manifest_path).read_text(encoding='utf-8'))
    archive = Path(archive_root).resolve()
    stage = Path(staging).resolve()
    if stage == Path(__file__).resolve().parents[1].resolve() or str(stage).lower().startswith(str(Path(__file__).resolve().parents[1]).lower() + os.sep):
        raise ValueError('staging must be outside the workspace')
    stage.mkdir(parents=True, exist_ok=True)
    rows, failures = [], 0
    for project in manifest.get('projects', [])[:sample]:
        for entry in project.get('sha256Files', [])[:max_files]:
            rel = entry['path']
            src = archive / rel
            expected = entry.get('sha256')
            ok = src.is_file() and sha256_file(src) == expected
            dst = stage / rel
            if src.is_file():
                dst.parent.mkdir(parents=True, exist_ok=True)
                if dst.exists():
                    return {'status': 'FAIL', 'reason': 'staging target already exists; refusing overwrite', 'path': str(dst)}
                shutil.copy2(src, dst)
                restored_ok = sha256_file(dst) == expected
            else:
                restored_ok = False
            if not (ok and restored_ok):
                failures += 1
            rows.append({'path': rel, 'sourceBytes': entry.get('size'),
                         'sourceSha256Matches': ok, 'restoreSha256Matches': restored_ok,
                         'workspaceUntouched': True})
    return {'status': 'PASS' if not failures else 'FAIL', 'projectCount': len(manifest.get('projects', [])),
            'archiveRoot': str(archive), 'staging': str(stage),
            'manifestProjectCount': manifest.get('projectCount'),
            'checkedFiles': len(rows), 'failures': failures, 'files': rows,
            'noWorkspaceWrite': True, 'stagingIsExternal': True}
