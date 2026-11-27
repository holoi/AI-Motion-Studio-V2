#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5 — formal security / offline QA aggregation.

Performs real HTTP checks against the running V2 server and aggregates the
existing M5 browser QA evidence.  The report written to
``docs/qa/m5-security-offline.json`` deliberately stays PARTIAL: browser
offline isolation is process-scoped (Chrome DNS/proxy denial), not OS-wide
host firewall isolation, and visual/user acceptance are never auto-promoted.

Run:  python tools/m5_security_offline_check.py [base_url]

The script is read-only apart from its own report.  It never calls the HTTP
Director ``/validate`` endpoint because that endpoint persists plans; hostile
plan checks use ``v2_director.validate_project_plan(..., persist=False)``.
"""
import sys

# Importing local tools must not create __pycache__ files in the workspace.
sys.dont_write_bytecode = True

import copy
import datetime
import hashlib
import http.client
import json
import pathlib
import re
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
QA = ROOT / "docs" / "qa"
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8301"
PARSED = urllib.parse.urlsplit(BASE)
HOST = PARSED.hostname or "127.0.0.1"
PORT = PARSED.port or 8301

TARGET = QA / "m5-security-offline.json"
BROWSER_QA = QA / "m5-browser-qa.json"
DIRECTOR_PROJECT = ROOT / "v2" / "data" / "director" / "projects" / "m4-story"
DIRECTOR_PLAN = ROOT / "evidence" / "m4-director-plan.json"

SENSITIVE_MARKERS = (
    "class H(http.server.simplehttprequesthandler)",
    "import m5_voice_proxy",
    "def _safe_suffix",
    "# notice",
    "[windows]",
    "root:x:0:0",
)
REJECT_STATUSES = (400, 403, 404, 405, 410)

checks = []


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def add(category, name, passed, detail, **extra):
    row = {"category": category, "name": name, "pass": bool(passed), "detail": detail}
    row.update(extra)
    checks.append(row)
    return row


def http_request(path, method="GET", body=None):
    """Send a raw request target; urllib would normalise traversal segments."""
    conn = None
    try:
        data = None
        headers = {"Connection": "close"}
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        conn = http.client.HTTPConnection(HOST, PORT, timeout=20)
        conn.request(method, path, body=data, headers=headers)
        response = conn.getresponse()
        raw = response.read()
        return {"httpStatus": response.status, "body": raw.decode("utf-8", "replace"),
                "bytes": len(raw), "error": None}
    except Exception as error:
        return {"httpStatus": None, "body": "", "bytes": 0, "error": str(error)[:300]}
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


def sensitive_hit(body):
    lowered = (body or "").lower()
    return [marker for marker in SENSITIVE_MARKERS if marker in lowered]


def rejection_check(category, name, path, method="GET", body=None):
    result = http_request(path, method, body)
    hits = sensitive_hit(result["body"])
    status = result["httpStatus"]
    passed = status in REJECT_STATUSES and not hits and result["error"] is None
    detail = f"HTTP {status}"
    if hits:
        detail += "; sensitive markers: " + ", ".join(hits)
    if result["error"]:
        detail += "; transport error: " + result["error"]
    return add(category, name, passed, detail, method=method, path=path,
               httpStatus=status, sensitiveContent=hits, responseBytes=result["bytes"])


def check_static_traversal():
    cases = [
        ("raw parent segment", "/v2/../tools/serve.py"),
        ("encoded %2e%2e", "/v2/%2e%2e/tools/serve.py"),
        ("double-encoded %252e%252e", "/v2/%252e%252e/tools/serve.py"),
        ("raw backslash parent", "/v2/..\\tools\\serve.py"),
        ("encoded backslash parent", "/v2/%2e%2e%5ctools%5cserve.py"),
        ("nested parent segments", "/v2/data/../../NOTICE.md"),
        ("absolute drive path", "/C:/Windows/win.ini"),
        ("encoded absolute path", "/%2FC%3A%2FWindows%2Fwin.ini"),
        ("API prefix traversal", "/api/v2/director/../../tools/serve.py"),
    ]
    for name, path in cases:
        rejection_check("staticTraversal", name, path)


def check_voice_proxy():
    violations = [
        ("unallowlisted open_folder GET", "GET", "/v2/api/voice/tts/open_folder", None),
        ("unallowlisted open_folder POST", "POST", "/v2/api/voice/tts/open_folder", {}),
        ("proxy prefix traversal", "GET", "/v2/api/voice/tts/../../../../etc/passwd", None),
        ("proxy prefix encoded traversal", "GET", "/v2/api/voice/%2e%2e/m5_voice_proxy.py", None),
        ("arbitrary suffix", "GET", "/v2/api/voice/tts/secret", None),
        ("traversal on allowed suffix", "GET", "/v2/api/voice/tts/health/../../../NOTICE.md", None),
        ("disallowed DELETE on health", "DELETE", "/v2/api/voice/tts/health", None),
        ("disallowed PUT on health", "PUT", "/v2/api/voice/tts/health", None),
    ]
    for name, method, path, body in violations:
        rejection_check("voiceProxyAllowlist", name, path, method, body)

    result = http_request("/v2/api/voice/tts/health")
    verdict = None
    if result["error"] is None and result["body"]:
        try:
            verdict = json.loads(result["body"])
        except (ValueError, TypeError):
            verdict = None
    ok = (result["httpStatus"] == 200 and isinstance(verdict, dict)
          and (verdict.get("status") == "ok" or verdict.get("ready") is True))
    voices = verdict.get("voices") if isinstance(verdict, dict) else None
    detail = (f"HTTP {result['httpStatus']}; status={(verdict or {}).get('status')!r}, "
              f"ready={(verdict or {}).get('ready')}, "
              f"voices={len(voices) if isinstance(voices, dict) else 0}")
    if result["error"]:
        detail += "; transport error: " + result["error"]
    add("voiceProxyAllowlist", "legitimate tts health still works", ok, detail,
        method="GET", path="/v2/api/voice/tts/health", httpStatus=result["httpStatus"])


def check_project_ids():
    cases = [
        ("raw traversal id", "GET", "/v2/api/projects/../../NOTICE.md", None),
        ("encoded slash traversal id", "GET", "/v2/api/projects/%2e%2e%2f%2e%2e%2fNOTICE.md", None),
        ("encoded backslash traversal id", "GET", "/v2/api/projects/..%5c..%5cNOTICE.md", None),
        ("uppercase invalid id", "GET", "/v2/api/projects/BAD_ID", None),
        ("overlong invalid id", "GET", "/v2/api/projects/" + "a" * 49, None),
        ("missing but well-formed id", "GET", "/v2/api/projects/zzzznotfound", None),
        ("invalid id on script write", "POST", "/v2/api/projects/BAD_ID/script", {"text": "x"}),
        ("invalid id on permanent delete", "DELETE", "/v2/api/projects/BAD_ID?confirm=1", None),
    ]
    for name, method, path, body in cases:
        rejection_check("projectIdBoundary", name, path, method, body)


def _snapshot_directory(path):
    if not path.is_dir():
        return {}
    return {entry.name: sha256_bytes(entry.read_bytes())
            for entry in path.iterdir() if entry.is_file()}


def _set_path(node, dotted, value):
    parts = dotted.split(".")
    cursor = node
    for part in parts[:-1]:
        cursor = cursor[part]
    cursor[parts[-1]] = value


def check_director_plans_readonly():
    """Read-only hostile-plan checks; the HTTP validate route persists and is avoided."""
    before = _snapshot_directory(DIRECTOR_PROJECT)
    try:
        sys.path.insert(0, str(TOOLS))
        import v2_director  # noqa: WPS433 - local import keeps this check isolated

        base_plan = json.loads(DIRECTOR_PLAN.read_text(encoding="utf-8"))
        cases = [
            ("eval code in name", "name", "eval(alert(1))", "arbitrary code"),
            ("script tag in caption style", "captionStyle.background", "<script>alert(1)</script>", "arbitrary code"),
            ("prototype pollution key", "__proto__", {"polluted": True}, "arbitrary code"),
            ("relative path traversal", "scenes[0].background", "../v2/data/secret", "path traversal"),
            ("absolute Windows path", "scenes[0].background", "D:\\Windows", "path traversal"),
            ("unknown exec action", "scenes[0].actions[0].action", "exec", "unknown action"),
        ]

        def mutate(dotted, value):
            hostile = copy.deepcopy(base_plan)
            parts = []
            for key, index in re.findall(r"([A-Za-z_][A-Za-z0-9_]*)|\[(\d+)\]", dotted):
                parts.append(key if key else int(index))
            cursor = hostile
            for part in parts[:-1]:
                cursor = cursor[part]
            cursor[parts[-1]] = value
            return hostile

        for name, dotted, value, needle in cases:
            hostile = mutate(dotted, value)
            verdict, error = v2_director.validate_project_plan(
                "m4-story", hostile, persist=False)
            errors = (verdict or {}).get("errors") or []
            text = " ".join(str(item) for item in errors)
            passed = (error is None and isinstance(verdict, dict)
                      and verdict.get("ok") is False and needle in text)
            add("directorPlanReadOnly", name, passed,
                f"persist=False; verdict.ok={(verdict or {}).get('ok')!r}; "
                + ("errors=" + "; ".join(str(item) for item in errors[:3]) if errors else "errors=[]"),
                needle=needle, validatorError=error)
    except Exception as error:
        add("directorPlanReadOnly", "validator setup", False,
            "read-only validator unavailable: " + str(error)[:300])

    after = _snapshot_directory(DIRECTOR_PROJECT)
    side_effects = sorted(
        [name for name in before if before[name] != after.get(name)]
        + [name for name in after if name not in before])
    add("directorPlanReadOnly", "no Director project files changed", not side_effects,
        "unchanged" if not side_effects else "changed: " + ", ".join(side_effects),
        sideEffects=side_effects, watchedFiles=sorted(before))
    return side_effects


def aggregate_browser_qa():
    summary = {
        "source": "docs/qa/m5-browser-qa.json",
        "sourceStatus": None,
        "sourceSha256": None,
        "generatedAt": None,
        "offline": None,
        "pageCount": 0,
        "failedPageCount": 0,
        "failedPages": [],
        "totalPageErrors": 0,
        "totalExternalRequests": 0,
        "isolationNote": ("Process-scoped Chrome DNS/proxy denial only; "
                          "OS-wide host firewall / network isolation is NOT claimed."),
    }
    try:
        raw = BROWSER_QA.read_bytes()
        data = json.loads(raw.decode("utf-8"))
        summary["sourceSha256"] = sha256_bytes(raw)
        pages = data.get("pages") if isinstance(data.get("pages"), list) else []
        failed = []
        errors = 0
        external = 0
        for page in pages if isinstance(pages, list) else []:
            if not isinstance(page, dict):
                failed.append("<non-object page entry>")
                continue
            if page.get("pass") is not True:
                failed.append(str(page.get("page") or page.get("url") or "<unknown>"))
            page_errors = page.get("pageErrors")
            page_external = page.get("externalRequests")
            errors += len(page_errors) if isinstance(page_errors, list) else 0
            external += len(page_external) if isinstance(page_external, list) else 0
        summary.update({
            "sourceStatus": data.get("status"),
            "generatedAt": data.get("generatedAt"),
            "offline": data.get("offline"),
            "pageCount": len(pages),
            "failedPageCount": len(failed),
            "failedPages": failed,
            "totalPageErrors": errors,
            "totalExternalRequests": external,
        })
        passed = (data.get("status") == "PASS" and summary["pageCount"] > 0
                  and not failed and errors == 0 and external == 0
                  and data.get("offline") is True)
        detail = (f"{summary['pageCount']} pages; failed={len(failed)}; "
                  f"pageErrors={errors}; externalRequests={external}; source={data.get('status')!r}")
    except Exception as error:
        passed = False
        detail = "cannot read/aggregate browser QA: " + str(error)[:300]
    add("browserOfflineAggregation", "aggregate m5-browser-qa.json", passed, detail)
    return summary


def main():
    check_static_traversal()
    check_voice_proxy()
    check_project_ids()
    side_effects = check_director_plans_readonly()
    browser = aggregate_browser_qa()

    failed = [row for row in checks if not row["pass"]]
    categories = {}
    for row in checks:
        bucket = categories.setdefault(row["category"], {"total": 0, "passed": 0, "failed": 0})
        bucket["total"] += 1
        bucket["passed" if row["pass"] else "failed"] += 1

    technical_status = "FAIL" if failed else "PASS"
    report = {
        # Overall status stays PARTIAL even when all technical checks pass:
        # OS-wide network isolation and user/visual sign-off are not claimed.
        "status": "PARTIAL",
        "generatedAt": utc_now(),
        "baseUrl": BASE,
        "assertion": ("Real HTTP traversal/proxy/project-id boundaries are rejected; "
                      "hostile Director plans are rejected by a read-only validator; "
                      "M5 browser QA is aggregated without upgrading scope."),
        "technicalCheckStatus": technical_status,
        "statuses": {
            "TECHNICAL_SECURITY_STATUS": technical_status,
            "HOST_NETWORK_ISOLATION_STATUS": "PARTIAL",
            "VISUAL_REVIEW_STATUS": "PARTIAL",
            "USER_ACCEPTANCE_STATUS": "PARTIAL",
        },
        "USER_ACCEPTANCE_STATUS": "PARTIAL",
        "VISUAL_REVIEW_STATUS": "PARTIAL",
        "HOST_NETWORK_ISOLATION_STATUS": "PARTIAL",
        "scopeNote": ("Offline verification is process-scoped (Chrome DNS/proxy denial). "
                      "Host firewall isolation was not applied and OS-wide isolation is not claimed. "
                      "Visual review and user acceptance remain PARTIAL."),
        "directorValidationMethod": ("In-process v2_director.validate_project_plan("
                                     "..., persist=False); HTTP /validate was not called "
                                     "because it persists plans."),
        "checkCount": len(checks),
        "passedCount": len(checks) - len(failed),
        "failedCount": len(failed),
        "categories": categories,
        "failedChecks": failed,
        "checks": checks,
        "browserOfflineAggregation": browser,
        "directorSideEffects": side_effects,
    }

    QA.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"m5 security/offline: status={report['status']} "
          f"technical={technical_status} checks={report['checkCount']} "
          f"failed={report['failedCount']}")
    print("report: " + str(TARGET.relative_to(ROOT)).replace("\\", "/"))
    for row in failed:
        print("FAIL " + row["category"] + "/" + row["name"] + ": " + row["detail"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
