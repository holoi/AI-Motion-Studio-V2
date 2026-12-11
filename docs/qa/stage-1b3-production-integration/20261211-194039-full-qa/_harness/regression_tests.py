#!/usr/bin/env python3
"""Run focused Stage 1B.3 and path-isolation regressions, capture structured evidence."""
import json
import os
import py_compile
import re
import subprocess
import sys
from pathlib import Path

EVID = Path(__file__).resolve().parents[1]
REPO = Path(r"D:\AI-Motion-Studio-V2")
LOGS = EVID / "regression_logs"

MODULES = [
    "tools.tests.test_stage1b3_director_resolution",
    "tools.tests.test_path_manager",
    "tools.tests.test_c2b2a1_voice_task_audio_paths",
    "tools.tests.test_c2b2b1_voice_backend_write_paths",
    "tools.tests.test_c2b2c_consolidated_path_isolation",
]

PYTEST_FILES = [
    "tools/tests/test_stage1b3_audio_trim.py",
    "tools/tests/test_stage1b3_caption_layout.py",
]

KNOWN_PREEXISTING_FAILURES = {
    "test_static_routing_audit": (
        "Pre-existing C2-B2A1 test/source mismatch: the test expects "
        "chunk_path_obj.is_relative_to(td) in merge_chunks, but the current "
        "modules/voice/backend/main.py still resolves manifest chunk audio paths "
        "without that containment check. Stage 1B.3 did not modify main.py. "
        "Gate C/D used backend-generated 12-hex task IDs and did not exercise "
        "tampered manifest paths."
    ),
}

COMPILE = [
    "tools/v2_director.py",
    "tools/v2_scene_build.py",
    "tools/m5_voice_service.py",
    "modules/voice/backend/main.py",
    "modules/voice/backend/backend_paths.py",
]


def main():
    LOGS.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.update({"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
    results = []
    for module in MODULES:
        out = subprocess.run([sys.executable, "-m", "unittest", module, "-v"], cwd=str(REPO),
                             capture_output=True, text=True, timeout=900, env=env)
        text = (out.stdout or "") + (out.stderr or "")
        (LOGS / (module.rsplit(".", 1)[-1] + ".log")).write_text(text, encoding="utf-8")
        match = re.search(r"Ran (\d+) tests? in", text)
        failed = re.findall(r"^(FAIL|ERROR):\s+(\S+)", text, re.M)
        failures = []
        for kind, name in failed:
            failures.append({"kind": kind, "test": name,
                             "knownPreexisting": name in KNOWN_PREEXISTING_FAILURES,
                             "reason": KNOWN_PREEXISTING_FAILURES.get(name)})
        results.append({
            "runner": "unittest",
            "module": module,
            "exitCode": out.returncode,
            "testsRun": int(match.group(1)) if match else None,
            "ok": out.returncode == 0 and "OK" in text,
            "failures": failures,
        })

    for rel in PYTEST_FILES:
        out = subprocess.run([sys.executable, "-m", "pytest", rel, "-q"], cwd=str(REPO),
                             capture_output=True, text=True, timeout=900, env=env)
        text = (out.stdout or "") + (out.stderr or "")
        (LOGS / (Path(rel).stem + ".log")).write_text(text, encoding="utf-8")
        passed = re.search(r"(\d+) passed", text)
        failed_tests = re.findall(r"^FAILED\s+(\S+)", text, re.M)
        results.append({
            "runner": "pytest",
            "module": rel,
            "exitCode": out.returncode,
            "testsRun": int(passed.group(1)) if passed else 0,
            "ok": out.returncode == 0,
            "failures": [{"kind": "FAILED", "test": name, "knownPreexisting": False, "reason": None}
                         for name in failed_tests],
        })

    compile_results = []
    for rel in COMPILE:
        try:
            py_compile.compile(str(REPO / rel), doraise=True)
            compile_results.append({"file": rel, "ok": True})
        except py_compile.PyCompileError as error:
            compile_results.append({"file": rel, "ok": False, "error": str(error)})

    all_failures = [failure for item in results for failure in item["failures"]]
    known_failures = [failure for failure in all_failures if failure["knownPreexisting"]]
    unexpected_failures = [failure for failure in all_failures if not failure["knownPreexisting"]]
    stage1b3_results = [item for item in results
                        if "stage1b3" in item["module"]]
    path_results = [item for item in results
                    if "c2b2" in item["module"] or "path_manager" in item["module"]]
    path_unexpected = [failure for item in path_results for failure in item["failures"]
                       if not failure["knownPreexisting"]]

    checks = {
        "stage1b3_tests_pass": all(item["ok"] for item in stage1b3_results),
        "stage1b3_tests_ran": all((item["testsRun"] or 0) > 0 for item in stage1b3_results),
        "all_sources_compile": all(item["ok"] for item in compile_results),
        "no_unexpected_failures": not unexpected_failures,
        "no_path_isolation_failures_beyond_known": not path_unexpected,
        "known_preexisting_static_routing_failure_present": any(
            failure["test"] == "test_static_routing_audit" for failure in known_failures),
        "full_suite_green": not all_failures,
    }
    result = {
        "gate": "regression-tests",
        "python": sys.version.split()[0],
        "cwd": str(REPO),
        "modules": results,
        "totalTests": sum(item["testsRun"] or 0 for item in results),
        "compile": compile_results,
        "knownPreexistingFailures": known_failures,
        "unexpectedFailures": unexpected_failures,
        "checks": checks,
        "stage1b3Pass": checks["stage1b3_tests_pass"] and checks["stage1b3_tests_ran"],
        "pass": checks["full_suite_green"],
        "classification": ("PASS" if checks["full_suite_green"]
                           else "KNOWN_PREEXISTING_FAILURE" if not unexpected_failures
                           else "FAIL"),
    }
    (EVID / "REGRESSION_TESTS.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
