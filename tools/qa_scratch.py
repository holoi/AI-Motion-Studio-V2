#!/usr/bin/env python3
"""Shared, run-owned QA scratch lifecycle for direct V2 QA entrypoints.

Scratch is created outside the workspace by default, carries an ownership
manifest, and is cleaned with a bounded retry. A persistent record outside the
run directory keeps the cleanup result even after the run directory is removed.
"""
import json, os, shutil, stat, subprocess, sys, tempfile, time, uuid

REPARSE = getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400)
WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = 'qa-scratch.json'
RECORDS = '.records'


def default_root():
    override = os.environ.get('V2_QA_SCRATCH_ROOT')
    if override:
        root = os.path.abspath(override)
    elif os.name == 'nt':
        base = os.environ.get('SystemRoot') or os.environ.get('WINDIR') or tempfile.gettempdir()
        root = os.path.join(base, 'Temp', 'ai-motion-studio-v2-qa')
    else:
        root = os.path.join(tempfile.gettempdir(), 'ai-motion-studio-v2-qa')
    try:
        inside = os.path.commonpath([os.path.abspath(WORKSPACE), os.path.abspath(root)]) == os.path.abspath(WORKSPACE)
    except ValueError:
        inside = False
    if inside:
        raise ValueError('QA scratch root must stay outside the V2 workspace')
    return root


def _reparse(path):
    try:
        return bool(os.lstat(path).st_file_attributes & REPARSE)
    except (AttributeError, OSError):
        return False


def _chain_reparse(path):
    cur = os.path.abspath(path)
    hits = []
    while True:
        if _reparse(cur):
            hits.append(cur)
        if os.path.normcase(cur) == os.path.normcase(os.path.abspath(os.path.splitdrive(cur)[0] + os.sep)):
            break
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return hits


def _inside(path, root):
    try:
        return os.path.commonpath([os.path.abspath(root), os.path.abspath(path)]) == os.path.abspath(root)
    except ValueError:
        return False


def _bytes(path):
    total = count = 0
    if not os.path.isdir(path):
        return total, count
    for base, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if not _reparse(os.path.join(base, d))]
        for name in files:
            try:
                total += os.path.getsize(os.path.join(base, name)); count += 1
            except OSError:
                pass
    return total, count


def _write(path, data):
    if not path:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


class QAScratchRun:
    def __init__(self, tool, root, path, manifest, record):
        self.tool, self.root, self.path = tool, root, path
        self.manifest, self.record = manifest, record
        self.data = json.load(open(record, encoding='utf-8'))
        self.cleanup_result = None

    @property
    def run_id(self):
        return self.data.get('runId')

    def child_env(self):
        """Return a child-process env; never mutates the global environment."""
        env = os.environ.copy()
        env['TEMP'] = self.path
        env['TMP'] = self.path
        env['V2_QA_RUN_ID'] = self.run_id
        return env

    def record_process(self, process, detail=None):
        entry = {'pid': process.pid if process else None, 'owned': True,
                 'createdAt': time.strftime('%Y-%m-%d %H:%M:%S')}
        if detail:
            entry.update(detail)
        self.data['process'] = entry
        self._save()

    def terminate(self, process, grace=5, hard=15):
        if process is None or process.poll() is not None:
            return {'terminated': False, 'reason': 'already-exited'}
        result = {'pid': process.pid, 'owned': True, 'terminated': False}
        try:
            process.terminate()
            process.wait(timeout=grace)
            result.update({'terminated': True, 'method': 'terminate'})
        except subprocess.TimeoutExpired:
            try:
                if os.name == 'nt':
                    subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                                   capture_output=True, timeout=hard)
                    method = 'owned-process-tree'
                else:
                    process.kill(); process.wait(timeout=hard)
                    method = 'kill'
                result.update({'terminated': True, 'method': method})
            except Exception as error:
                result['error'] = type(error).__name__ + ': ' + str(error)[:200]
        except Exception as error:
            result['error'] = type(error).__name__ + ': ' + str(error)[:200]
        self.data['processTermination'] = result
        self._save()
        return result

    def _save(self):
        if os.path.isfile(self.manifest):
            _write(self.manifest, self.data)
        _write(self.record, self.data)

    def _safe(self):
        return (verify_path(self.path, self.root)
                and self.data.get('runId') == os.path.basename(self.path)
                and self.data.get('tool') == self.tool
                and not _chain_reparse(self.path))

    def cleanup(self, retain=False, reason='', attempts=2):
        size, files = _bytes(self.path)
        errors = []
        if retain:
            retained = {'path': self.path, 'reason': reason or 'explicit keep policy',
                        'sizeBytes': size, 'files': files}
            self.data.update({'status': 'RETAINED', 'retention': retained,
                              'cleanupResult': {'status': 'RETAINED', 'retainedPath': self.path},
                              'completedAt': time.strftime('%Y-%m-%d %H:%M:%S')})
            self._save()
            self.cleanup_result = self.data['cleanupResult']
            return self.cleanup_result
        if not self._safe():
            errors.append({'attempt': 0, 'error': 'path safety gate rejected cleanup'})
            ok = False
        elif not os.path.exists(self.path):
            ok = True
        else:
            ok = False
            for attempt in range(1, max(1, attempts) + 1):
                try:
                    shutil.rmtree(self.path)
                except Exception as error:
                    errors.append({'attempt': attempt, 'error': type(error).__name__ + ': ' + str(error)[:200]})
                    continue
                if not os.path.exists(self.path):
                    ok = True
                    break
                errors.append({'attempt': attempt, 'error': 'path still present after removal'})
        self.cleanup_result = {'status': 'CLEANED' if ok else 'CLEANUP_FAILED', 'ok': ok,
                               'attempts': len(errors) or 1, 'errors': errors,
                               'bytes': size, 'files': files,
                               'completedAt': time.strftime('%Y-%m-%d %H:%M:%S')}
        self.data.update({'status': 'CLEANED' if ok else 'CLEANUP_FAILED', 'cleanupResult': self.cleanup_result,
                          'completedAt': self.cleanup_result['completedAt']})
        if not ok:
            self.cleanup_result['retainedPath'] = self.path
            self.data['cleanupResult'] = self.cleanup_result
        _write(self.record, self.data)
        return self.cleanup_result

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        result = self.cleanup()
        if not result.get('ok'):
            print('QA_SCRATCH CLEANUP_FAILED run=%s path=%s errors=%s' %
                  (self.run_id, self.path, result.get('errors')), file=sys.stderr)
        return False


def start_run(tool, evidence_destination=None, retention_policy='DELETE_AFTER_RUN'):
    root = default_root()
    os.makedirs(root, exist_ok=True)
    run_id = time.strftime('%Y%m%dT%H%M%S') + '-' + uuid.uuid4().hex[:8]
    path = os.path.join(root, run_id)
    os.makedirs(path, exist_ok=False)
    data = {'runId': run_id, 'tool': tool, 'scratchRoot': root, 'path': path,
            'createdAt': time.strftime('%Y-%m-%d %H:%M:%S'), 'ownerPid': os.getpid(),
            'status': 'RUNNING', 'retentionPolicy': retention_policy,
            'evidenceDestination': evidence_destination or '', 'process': None, 'cleanupResult': None}
    manifest = os.path.join(path, MANIFEST)
    record = os.path.join(root, RECORDS, run_id + '.json')
    _write(manifest, data)
    _write(record, data)
    return QAScratchRun(tool, root, path, manifest, record)


def verify_path(path, root=None):
    root = root or default_root()
    return (os.path.isdir(path) and _inside(path, root)
            and not _reparse(root) and not _chain_reparse(path))


def orphans(root=None):
    """Read-only discovery of owned runs that never reported CLEANED."""
    root = root or default_root()
    items = []
    records = os.path.join(root, RECORDS)
    if os.path.isdir(records):
        for name in sorted(os.listdir(records)):
            if not name.endswith('.json'):
                continue
            try:
                data = json.load(open(os.path.join(records, name), encoding='utf-8'))
            except Exception:
                continue
            if data.get('status') == 'CLEANED' or data.get('retentionPolicy') == 'RETAINED_BY_USER':
                continue
            size, files = _bytes(data.get('path') or '')
            items.append({'runId': data.get('runId'), 'tool': data.get('tool'), 'path': data.get('path'),
                          'createdAt': data.get('createdAt'), 'status': data.get('status'),
                          'retentionPolicy': data.get('retentionPolicy'), 'sizeBytes': size, 'files': files,
                          'cleanupStatus': (data.get('cleanupResult') or {}).get('status')})
    return items


if __name__ == '__main__':
    action = sys.argv[1] if len(sys.argv) > 1 else 'orphans'
    if action == 'orphans':
        print(json.dumps({'scratchRoot': default_root(), 'orphans': orphans()}, ensure_ascii=False, indent=2))
    else:
        print('usage: python tools/qa_scratch.py orphans', file=sys.stderr)
        raise SystemExit(2)
