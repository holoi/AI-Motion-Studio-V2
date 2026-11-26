#!/usr/bin/env python3
"""Milestone 2 — kiểm tra offline thật cho mọi trang V2 (và Studio gốc).

Mỗi trang được mở trong Chrome với `--offline`: mọi DNS ngoài localhost bị từ chối.
Mọi request mà TRANG đó khởi tạo tới host ngoài được ghi lại và phải là danh sách rỗng.
Mỗi lượt có timeout riêng; nếu không hoàn tất trong timeout, báo PARTIAL chứ không treo suite.

Chạy:  python tools/v2_offline_check.py [base_url]
"""
import json, os, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
QA = ROOT / 'docs' / 'qa'
PY = ROOT / '.venv' / 'Scripts' / 'python.exe'
CHROME = os.environ.get('CHROME_BIN') or r'C:\Program Files\Google\Chrome\Application\chrome.exe'
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8300'
TIMEOUT = 120

PAGES = [
    ('v2-home', BASE + '/v2/index.html', ['--wait-js', "document.title.includes('Milestone 2')"]),
    ('v2-library', BASE + '/v2/library.html', ['--wait', 'DONE']),
    ('v2-builder', BASE + '/v2/builder.html', ['--wait', 'DONE']),
    ('v2-catalog', BASE + '/v2/catalog.html', ['--wait', 'DONE']),
    ('studio', BASE + '/studio/index.html', ['--wait-js', "document.title.includes('Studio nh')"]),
    ('m2-action-test', BASE + '/v2/render/action-test/index.html',
     ['--wait-js', "!!window.__timelines && !!window.__timelines['m2-action-test']"]),
    ('m2-family-scene', BASE + '/v2/scenes/m2-family-scene/index.html',
     ['--wait-js', "!!window.__timelines && !!window.__timelines['m2-family-scene']"]),
]


def check(name, url, wait_args):
    errors = QA / f'm2-offline-{name}-errors.txt'
    network = QA / f'm2-offline-{name}-network.json'
    command = [str(PY), str(ROOT / 'tools' / 'chrome_run.py'), url, '--chrome', CHROME,
               '--offline', '--network-log', str(network), '--log', str(errors),
               '--timeout', str(TIMEOUT), '--size', '1440x900'] + wait_args
    started, result = time.time(), None
    try:
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT + 30)
        exit_code, detail = result.returncode, result.stderr.strip()[:400]
    except subprocess.TimeoutExpired as error:
        exit_code, detail = None, f'harness timeout after {TIMEOUT + 30}s: {error}'
    seconds = round(time.time() - started, 2)
    page_errors = errors.read_text(encoding='utf-8').strip() if errors.exists() else ''
    external = json.loads(network.read_text(encoding='utf-8')) if network.exists() else [{'error': 'no network log'}]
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
    report = {'tool': 'tools/v2_offline_check.py', 'browser': CHROME, 'base': BASE,
              'dns_policy': 'MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost',
              'per_page_timeout_s': TIMEOUT, 'status': overall, 'checks': results}
    target = QA / 'm2-offline-results.json'
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for r in results:
        print(f"{r['status']:7s} {r['name']:16s} {r['seconds']:6.2f}s  external={len(r['external_requests'])}  errors={len(r['page_errors'])}")
    print(f'overall: {overall} → {target.relative_to(ROOT)}')
    sys.exit(0 if overall == 'PASS' else 2)


if __name__ == '__main__':
    main()
