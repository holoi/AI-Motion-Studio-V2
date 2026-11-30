#!/usr/bin/env python3
"""Read-only Storage Manager data source for the V2 Studio.

All values come from the workspace, the configured QA scratch root, the
Maintenance 02 archive manifest, and real maintenance reports. No path is
accepted from the request; no delete endpoint is provided.
"""
import json, os, stat, threading, time

import qa_scratch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs', 'maintenance')
REPARSE = getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400)
SCAN_TIMEOUT = 60
CACHE_TTL = 30
_LOCK = threading.Lock()
_CACHE = {'data': None, 'at': 0.0}


def archive_root():
    configured = os.environ.get('V2_STORAGE_ARCHIVE_ROOT')
    return os.path.abspath(configured) if configured else os.path.abspath(ROOT + '-QA-Archive/maintenance-02')


def _reparse(path):
    try:
        return bool(os.lstat(path).st_file_attributes & REPARSE)
    except (AttributeError, OSError):
        return False


def _scan(path, deadline):
    result = {'bytes': 0, 'files': 0, 'directories': 0, 'exists': os.path.exists(path), 'partial': False}
    if not result['exists'] or _reparse(path):
        result['exists'] = os.path.isdir(path) and not _reparse(path)
        return result
    for base, dirs, files in os.walk(path, followlinks=False):
        if time.monotonic() > deadline:
            result['partial'] = True
            break
        dirs[:] = [d for d in dirs if not _reparse(os.path.join(base, d))]
        result['directories'] += len(dirs)
        for name in files:
            fp = os.path.join(base, name)
            if _reparse(fp):
                continue
            try:
                result['bytes'] += os.path.getsize(fp)
                result['files'] += 1
            except OSError:
                pass
            if time.monotonic() > deadline:
                result['partial'] = True
                break
        if result['partial']:
            break
    return result


def _paths():
    return {
        'workspace': ROOT,
        'scratch': qa_scratch.default_root(),
        'archives': archive_root(),
        'projectData': os.path.join(ROOT, 'v2', 'data', 'director', 'projects'),
        'renderOutput': os.path.join(ROOT, 'v2', 'output'),
        'renderJobs': os.path.join(ROOT, 'v2', 'render'),
        'voiceModels': os.path.join(ROOT, 'modules', 'voice', 'models'),
        'voiceAudio': os.path.join(ROOT, 'modules', 'voice', 'data', 'audio'),
        'dependencies': [os.path.join(ROOT, '.venv'), os.path.join(ROOT, 'modules', 'voice', '.venv'),
                         os.path.join(ROOT, 'node_modules'), os.path.join(ROOT, 'vendor')],
        'git': os.path.join(ROOT, '.git'),
        'evidence': os.path.join(ROOT, 'evidence'),
        'tmp': os.path.join(ROOT, 'tmp'),
    }


def _combined(paths, deadline):
    out = {'bytes': 0, 'files': 0, 'directories': 0, 'paths': [], 'partial': False}
    for path in paths:
        item = _scan(path, deadline)
        for key in ('bytes', 'files', 'directories'):
            out[key] += item[key]
        out['paths'].append({'path': os.path.relpath(path, ROOT).replace('\\', '/'), **item})
        out['partial'] = out['partial'] or item['partial']
    return out


def scan(force=False, timeout=SCAN_TIMEOUT):
    now = time.monotonic()
    with _LOCK:
        if not force and _CACHE['data'] and now - _CACHE['at'] < CACHE_TTL:
            return dict(_CACHE['data'])
    started = time.strftime('%Y-%m-%d %H:%M:%S')
    t0 = time.monotonic()
    deadline = t0 + max(1, min(timeout, SCAN_TIMEOUT))
    paths = _paths()
    data = {'type': 'STORAGE_SUMMARY', 'scanStartedAt': started, 'scanStatus': 'OK', 'warnings': [],
            'scanTimeoutSeconds': SCAN_TIMEOUT, 'cacheTtlSeconds': CACHE_TTL,
            'roots': {k: v for k, v in paths.items() if isinstance(v, str)},
            'archiveRoot': paths['archives']}
    groups = {
        'workspace': paths['workspace'],
        'scratch': paths['scratch'],
        'archives': paths['archives'],
        'projectData': paths['projectData'],
        'renderOutput': paths['renderOutput'],
        'renderJobs': paths['renderJobs'],
        'voiceModels': paths['voiceModels'],
        'voiceAudio': paths['voiceAudio'],
        'git': paths['git'],
        'evidence': paths['evidence'],
        'residualTmp': paths['tmp'],
    }
    for name, path in groups.items():
        data[name] = _scan(path, deadline)
    data['dependencies'] = _combined(paths['dependencies'], deadline)
    for name, item in data.items():
        if isinstance(item, dict) and item.get('partial'):
            data['scanStatus'] = 'PARTIAL'
            data['warnings'].append('%s scan exceeded its time budget' % name)
    data['note'] = ('Workspace figures may overlap category figures. Scratch and archive roots live outside '
                    'the workspace; they are reported separately, never moved or deleted by this API.')
    data['scanDurationSeconds'] = round(time.monotonic() - t0, 3)
    data['scannedAt'] = time.strftime('%Y-%m-%d %H:%M:%S')
    with _LOCK:
        _CACHE['data'] = data
        _CACHE['at'] = time.monotonic()
    return dict(data)


def candidates(force=False):
    summary = scan(force=force)
    items = []
    for run in qa_scratch.orphans():
        items.append({'kind': 'RUN_OWNED_SCRATCH', 'path': run['path'], 'runId': run['runId'],
                      'tool': run['tool'], 'sizeBytes': run['sizeBytes'], 'files': run['files'],
                      'createdAt': run['createdAt'], 'processStatus': run['status'],
                      'cleanupStatus': run['cleanupStatus'], 'action': 'MANUAL_REVIEW',
                      'reason': 'Owned run without CLEANED result; never auto-deleted.'})
    preview = os.path.join(ROOT, 'modules', 'voice', 'data', 'audio', 'preview')
    if os.path.isdir(preview):
        items.append({'kind': 'PREVIEW_CACHE', 'path': preview, 'runId': None, 'tool': 'voice_engine',
                      'sizeBytes': summary['voiceAudio']['bytes'], 'files': summary['voiceAudio']['files'],
                      'createdAt': None, 'processStatus': 'UNKNOWN', 'cleanupStatus': 'NOT_EVALUATED',
                      'action': 'MANUAL_REVIEW', 'reason': 'Preview path detected; ownership not proven, read-only.'})
    for rel, kind in (('v2/render/tmp', 'INTERMEDIATE_ARTIFACT'), ('v2/render/cache', 'INTERMEDIATE_ARTIFACT'),
                      ('tmp', 'UNKNOWN_DEPENDENCY')):
        path = os.path.join(ROOT, rel.replace('/', os.sep))
        if os.path.isdir(path):
            stat_data = _scan(path, time.monotonic() + 2)
            items.append({'kind': kind, 'path': path, 'runId': None, 'tool': 'UNKNOWN_GENERATOR',
                          'sizeBytes': stat_data['bytes'], 'files': stat_data['files'], 'createdAt': None,
                          'processStatus': 'UNKNOWN', 'cleanupStatus': 'NOT_EVALUATED',
                          'action': 'MANUAL_REVIEW', 'reason': 'Detected only; no user/project/revision dependency proof.'})
    return {'type': 'STORAGE_CANDIDATES', 'generatedAt': time.strftime('%Y-%m-%d %H:%M:%S'),
            'scanStatus': summary['scanStatus'], 'candidateCount': len(items), 'items': items,
            'policy': 'Read-only. No arbitrary path is accepted and no permanent delete endpoint exists.'}


def archives():
    manifest_path = os.path.join(DOCS, 'maintenance-02', 'archive-manifest.json')
    if not os.path.isfile(manifest_path):
        return {'type': 'STORAGE_ARCHIVES', 'status': 'MISSING_MANIFEST', 'archiveRoot': archive_root(),
                'projects': [], 'projectCount': 0}
    try:
        data = json.load(open(manifest_path, encoding='utf-8'))
    except Exception as error:
        return {'type': 'STORAGE_ARCHIVES', 'status': 'ERROR', 'error': type(error).__name__ + ': ' + str(error),
                'archiveRoot': archive_root(), 'projects': [], 'projectCount': 0}
    projects = []
    for item in data.get('projects', []):
        projects.append({'projectId': item.get('projectId'), 'name': item.get('projectName'),
                         'sourceMilestone': item.get('sourceMilestone'),
                         'originalPaths': item.get('originalPaths', []), 'archivePaths': item.get('archivePaths', []),
                         'fileCount': item.get('fileCount'), 'byteCount': item.get('byteCount'),
                         'integrityStatus': 'PASS' if item.get('integrityVerified') else 'UNVERIFIED',
                         'restoreInstructions': item.get('restoreInstructions', data.get('restoreContract', ''))})
    return {'type': 'STORAGE_ARCHIVES', 'status': 'OK', 'archiveRoot': data.get('archiveRoot', archive_root()),
            'createdAt': data.get('createdAt'), 'projectCount': len(projects), 'projects': projects,
            'skipped': data.get('skipped', []), 'restoreContract': data.get('restoreContract', ''),
            'readOnly': True}


def history():
    files = [
        ('maintenance-01', 'PROJECT_STORAGE_AUDIT.md'), ('maintenance-01', 'cleanup-verification.json'),
        ('maintenance-02', 'CLEANUP_EXECUTION_REPORT.md'), ('maintenance-02', 'storage-before-after.json'),
        ('maintenance-02', 'archive-manifest.json'), ('maintenance-03', 'STORAGE_LIFECYCLE_REPORT.md'),
        ('maintenance-03', 'maintenance-03-verification.json'),
    ]
    items = []
    for milestone, name in files:
        path = os.path.join(DOCS, milestone, name)
        entry = {'milestone': milestone, 'file': name,
                 'reportPath': os.path.relpath(path, ROOT).replace('\\', '/'),
                 'present': os.path.isfile(path)}
        if entry['present']:
            entry['bytes'] = os.path.getsize(path)
            entry['modifiedAt'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(path)))
        items.append(entry)
    return {'type': 'STORAGE_HISTORY', 'generatedAt': time.strftime('%Y-%m-%d %H:%M:%S'),
            'items': items, 'readOnly': True}
