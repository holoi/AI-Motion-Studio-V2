#!/usr/bin/env python3
"""Milestone 3 — kiểm tra offline thật cho Scene Studio và hai composition M3.

Dùng chrome_run.py với --offline: DNS ngoài localhost bị từ chối, mọi request
trang khởi tạo tới host khác được ghi vào network log và phải là danh sách rỗng.
Script này không sửa kết quả M2 (docs/qa/m2-offline-results.json).

Chạy:  python tools/m3_offline_check.py [base_url]
"""
import json, os, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
QA = ROOT / 'docs' / 'qa'
PY = ROOT / '.venv' / 'Scripts' / 'python.exe'
CHROME = os.environ.get('CHROME_BIN') or r'C:\Program Files\Google\Chrome\Application\chrome.exe'
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8300'
TIMEOUT = 150

PAGES = [
    ('m3-scene-studio', BASE + '/v2/scene.html', ['--wait', 'DONE,ERROR', '--fail-on-error']),
    ('m3-family-composition', BASE + '/v2/scenes/m3-family-story/index.html',
     ['--wait-js', "!!window.__timelines && !!window.__timelines['m3-family-story']"]),
    ('m3-vertical-composition', BASE + '/v2/scenes/m3-vertical-story/index.html',
     ['--wait-js', "!!window.__timelines && !!window.__timelines['m3-vertical-story']"]),
    ('m3-camera-composition', BASE + '/v2/scenes/m3-camera-test/index.html',
     ['--wait-js', "!!window.__timelines && !!window.__timelines['m3-camera-test']"]),
]


def check(name, url, wait_args):
    errors = QA / f'm3-offline-{name}-errors.txt'
    network = QA / f'm3-offline-{name}-network.json'
    command = [str(PY), str(ROOT / 'tools' / 'chrome_run.py'), url, '--chrome', CHROME,
               '--offline', '--network-log', str(network), '--log', str(errors),
               '--timeout', str(TIMEOUT), '--size', '1600x1000'] + wait_args
    started = time.time()
    try:
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT + 30)
        exit_code, detail = result.returncode, result.stderr.strip()[:400]
    except subprocess.TimeoutExpired as error:
        exit_code, detail = None, f'harness timeout after {TIMEOUT + 30}s: {error}'
    seconds = round(time.time() - started, 2)
    page_errors = errors.read_text(encoding='utf-8').strip() if errors.exists() else ''
    try:
        external = json.loads(network.read_text(encoding='utf-8')) if network.exists() else [{'error': 'no network log'}]
    except (ValueError, OSError):
        external = [{'error': 'invalid network log'}]
    if exit_code is None:
        status = 'PARTIAL'
    elif exit_code == 0 and not page_errors and not external:
        status = 'PASS'
    else:
        status = 'FAIL'
    return {'name': name, 'url': url, 'status': status, 'exit_code': exit_code, 'seconds': seconds,
            'wait': wait_args, 'page_errors': page_errors, 'external_requests': external, 'detail': detail}


def main():
    QA.mkdir(parents=True, exist_ok=True)
    results = [check(*page) for page in PAGES]
    overall = 'PASS' if all(r['status'] == 'PASS' for r in results) else (
        'PARTIAL' if any(r['status'] == 'PARTIAL' for r in results) else 'FAIL')
    report = {'tool': 'tools/m3_offline_check.py', 'browser': CHROME, 'base': BASE,
              'dns_policy': 'MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost',
              'per_page_timeout_s': TIMEOUT, 'status': overall, 'checks': results,
              'note': 'Không tuyên bố này là visual review; chỉ kiểm tra request/JS offline.'}
    target = QA / 'm3-offline-results.json'
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for r in results:
        print(f"{r['status']:7s} {r['name']:25s} {r['seconds']:6.2f}s  external={len(r['external_requests'])}  errors={len(r['page_errors'])}")
    print(f'overall: {overall} → {target.relative_to(ROOT)}')
    sys.exit(0 if overall == 'PASS' else 2)


if __name__ == '__main__':
    main()
