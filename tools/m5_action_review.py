#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5.1 — Action Review evidence from the committed M5 baseline.

    python tools/m5_action_review.py

Read-only, offline and reproducible from the repository root.  The tool:

  * builds a 24-action review matrix from tools/action-catalog.json,
    v2/data/scene-library.json, v2/data/catalog.json and the committed
    evidence/m5-action-catalog.json;
  * measures REAL VGCharacter.sequence() durations in headless Chrome through
    tools/chrome_run.py and the new tools/m5_action_review.html page, which
    imports runtime/index.js and reads GSAP timeline.duration();
  * optionally invokes the existing tools/reel.py --only ... --render --clips
    to make short verification videos, then records real bytes/SHA256/ffprobe;
  * writes docs/qa/m5-1-action-review.json.

Nothing here grants visual or user acceptance.  With no explicit approval
record, every action remains `runtime-verified / visual-pending`.  Standard
library only; the only HTTP server is a loopback file server for the probe.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
EVIDENCE = ROOT / "evidence" / "m5-1-actions"
QA_FILE = ROOT / "docs" / "qa" / "m5-1-action-review.json"

TOOL_VERSION = "m5-action-review/1.0.0"
SCHEMA_VERSION = "m5-1-action-review/1"
RUNTIME_EXPECTED = "0.81.0"
GSAP_EXPECTED = "3.15.1"
HYPERFRAMES_EXPECTED = "0.9.52"

REQUESTED_ACTIONS = [
    "idle", "walk", "face", "lookAt", "nod", "shake", "wave", "point",
    "sitDown", "standUp", "laugh", "worry", "express", "wipeTears",
    "headInHands", "ponder", "phoneUp", "phoneDown", "hug", "patShoulder",
    "highFive", "handOver", "take", "speak",
]

# Representative catalog demo row for each requested action.  These labels are
# data pointers into tools/action-catalog.json; no step or duration is invented.
PRIMARY_ROW = {
    "idle": "idle",
    "walk": "walk",
    "face": "face right → front",
    "lookAt": "lookAt",
    "nod": "nod",
    "shake": "shake",
    "wave": "wave",
    "point": "point",
    "sitDown": "sitDown → standUp",
    "standUp": "sitDown → standUp",
    "laugh": "laugh",
    "worry": "worry",
    "express": "express happy",
    "wipeTears": "wipeTears",
    "headInHands": "headInHands",
    "ponder": "ponder",
    "phoneUp": "phoneUp → explain → phoneDown",
    "phoneDown": "phoneUp → explain → phoneDown",
    "hug": "hug (person)",
    "patShoulder": "patShoulder (person)",
    "highFive": "highFive (person)",
    "handOver": "handOver",
    "take": "take",
    "speak": "speak",
}

# Short verification reel: interaction-heavy rows, not a visual acceptance set.
VIDEO_LABELS = [
    "face right → front", "lookAt", "sitDown → standUp",
    "phoneUp → explain → phoneDown", "hug (person)", "patShoulder (person)",
    "highFive (person)", "handOver", "take", "speak", "express happy",
    "wave", "walk",
]

CHARACTER_PLAN = [
    {
        "id": "young_man",
        "role": "male · V2 preset",
        "sources": ["v2/data/presets/young_man.json", "v2/data/catalog.json"],
    },
    {
        "id": "young_woman",
        "role": "female · V2 preset",
        "sources": ["v2/data/presets/young_woman.json", "v2/data/catalog.json"],
    },
    {
        "id": "u_character_15f55ff6",
        "role": "male · V2 user record from Character Builder",
        "sources": ["v2/data/characters/u_character_15f55ff6.json", "v2/data/catalog.json"],
    },
    {
        "id": "boy",
        "role": "child · real V2 catalog id (no V2 child preset exists)",
        "sources": ["v2/data/catalog.json", "characters/boy.js"],
    },
]

SOURCE_KEYS = [
    ("action_catalog", "tools/action-catalog.json"),
    ("scene_library", "v2/data/scene-library.json"),
    ("v2_catalog", "v2/data/catalog.json"),
    ("m5_action_catalog_evidence", "evidence/m5-action-catalog.json"),
    ("runtime_index", "runtime/index.js"),
    ("gsap_vendor", "vendor/gsap-3.15.1.min.js"),
    ("actions_html_reference", "tools/actions.html"),
    ("chrome_run", "tools/chrome_run.py"),
    ("reel_tool", "tools/reel.py"),
]


# --------------------------------------------------------------------------- #
# Small IO helpers                                                            #
# --------------------------------------------------------------------------- #

def read_json(path: Path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.replace(temp, path)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_digests() -> list:
    rows = []
    for key, relative in SOURCE_KEYS:
        path = ROOT / relative
        present = path.is_file()
        data = path.read_bytes() if present else b""
        rows.append({
            "key": key,
            "path": relative,
            "present": present,
            "bytes": len(data),
            "sha256": sha256_bytes(data) if present else None,
        })
    return rows


def clean_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def step_word(step):
    return step[0] if isinstance(step, list) and step else (step if isinstance(step, str) else None)


def find_step(steps, action: str):
    for step in steps or []:
        if step_word(step) == action:
            return step
    return None


def clone(value):
    return json.loads(json.dumps(value, ensure_ascii=False))


# --------------------------------------------------------------------------- #
# Matrix construction (all facts come from committed JSON)                    #
# --------------------------------------------------------------------------- #

def verify_characters(v2_catalog: dict):
    known = {item.get("id") for item in v2_catalog.get("people", [])}
    records = []
    for item in CHARACTER_PLAN:
        files = [(ROOT / path).is_file() for path in item["sources"]]
        records.append({
            "id": item["id"],
            "role": item["role"],
            "inV2CatalogPeople": item["id"] in known,
            "sourceFilesExist": all(files),
            "sources": item["sources"],
            "configPath": ("/configs/" + item["id"] + ".json")
            if (ROOT / "configs" / (item["id"] + ".json")).is_file() else None,
        })
    return records


def build_requirements(action: str, step, row: dict, library: dict) -> dict:
    requirements = {
        "target": None,
        "partner": None,
        "heldProps": [],
        "seatProp": None,
        "wearPerson": list(row.get("wearPerson") or []),
        "notes": [],
    }
    args = step[1:] if isinstance(step, list) else []
    if action in ("face", "lookAt") and args:
        target = args[0]
        requirements["target"] = {
            "kind": "direction" if isinstance(target, str) else "point",
            "value": clone(target),
            "source": "tools/action-catalog.json steps",
        }
        requirements["notes"].append(
            "The runtime method takes a direction/point, not a new actor; the exact "
            "direction or point from the catalog demo row is passed to sequence()."
        )
    if row.get("person"):
        requirements["partner"] = {
            "id": row["person"],
            "personSteps": clone(row.get("personSteps") or []),
            "gapPx": row.get("personGap"),
            "scale": row.get("personScale"),
            "items": clone(row.get("personItems") or None),
            "itemsHidden": bool(row.get("personItemsHidden")),
            "source": "tools/action-catalog.json",
        }
    held = {item.get("id"): item for item in library.get("heldProps", [])}
    for side, kind in (row.get("items") or {}).items():
        library_item = held.get("held-" + str(kind))
        requirements["heldProps"].append({
            "hand": side,
            "kind": str(kind),
            "sceneField": "characters[].holds",
            "libraryId": library_item.get("id") if library_item else None,
            "interactionVerified": bool(library_item and library_item.get("interactionVerified")),
        })
    if action in ("sitDown", "standUp"):
        seat = next((prop for prop in library.get("props", [])
                     if action in (prop.get("compatibleActions") or []) and prop.get("kind") in ("stool", "chair")), None)
        if seat:
            requirements["seatProp"] = {
                "id": seat.get("id"),
                "kind": seat.get("kind"),
                "anchor": clone(seat.get("anchors") or {}),
                "sceneField": seat.get("sceneField"),
                "source": "v2/data/scene-library.json props[] compatibleActions",
            }
        requirements["notes"].append(
            "The action-catalog demo row has no prop field; scene-library.json declares "
            "stool/chair compatible with sitDown/standUp. A real stool prop is created "
            "in the browser probe and its requirement is recorded here."
        )
    return requirements


def build_matrix(catalog: dict, library: dict, v2_catalog: dict, evidence: dict):
    people_rows = catalog.get("people", [])
    by_label = {row.get("label"): row for row in people_rows}
    entries = [item for item in evidence.get("entries", []) if item.get("domain") == "people"]
    entry_by_label = {item.get("label"): item for item in entries}
    groups = (evidence.get("runtimeSnapshot") or {}).get("personGroups") or {}
    verified = (evidence.get("reviewPolicy") or {}).get("directorVerifiedActions") or {}
    unverified = set((evidence.get("reviewPolicy") or {}).get("directorUnverifiedInteractions") or [])

    library_actions = library.get("actions", [])
    catalog_actions = set(v2_catalog.get("personActions", []))

    matrix = []
    for action in REQUESTED_ACTIONS:
        label = PRIMARY_ROW[action]
        row = by_label.get(label)
        entry = entry_by_label.get(label)
        problems = []
        if not row:
            problems.append("missing action-catalog row " + label)
            row = {}
        if not entry:
            problems.append("missing m5-action-catalog entry " + label)
            entry = {}
        steps = clone(entry.get("steps") or row.get("steps") or [])
        primary_step = find_step(steps, action)
        if primary_step is None:
            problems.append("requested runtime method not present in representative demo steps")
            primary_step = [action]
        method = step_word(primary_step)

        method_evidence = next((item for item in entry.get("actions", []) if item.get("name") == method), None)
        qualification = (method_evidence or {}).get("qualification")
        if qualification != "runtime-verified":
            problems.append("method qualification is not runtime-verified: " + str(qualification))
        unsupported = list(entry.get("unsupportedSteps") or [])
        if unsupported:
            problems.append("unsupported steps: " + ", ".join(map(str, unsupported)))

        all_labels = sorted({
            item.get("label") for item in people_rows
            if any(step_word(step) == method for step in (item.get("steps") or []))
        })
        for item in entries:
            if item.get("primaryAction") == action and item.get("label"):
                all_labels.append(item["label"])
        all_labels = sorted(set(all_labels))

        context_labels = sorted({
            item.get("id") for item in library_actions
            if item.get("id") == method or item.get("action") == method
            or any(step_word(step) == method for step in (item.get("steps") or []))
        })
        library_action = next((item for item in library_actions
                               if item.get("id") == action or item.get("action") == action
                               or any(step_word(step) == action for step in (item.get("steps") or []))), {})
        hint = library_action.get("durationHint")
        runtime_method = (method_evidence or {}).get("runtime") or {}
        method_info = runtime_method.get("method") or {}

        setup = {key: clone(row[key]) for key in (
            "steps", "items", "itemsHidden", "wearPerson", "person", "personSteps",
            "personGap", "personScale", "personItems", "personItemsHidden",
            "pet", "wear", "stand", "scale", "personAt", "personFront",
        ) if key in row}
        requirements = build_requirements(action, primary_step, row, library)

        matrix.append({
            "action": action,
            "status": "runtime-verified / visual-pending" if not problems else "unsupported",
            "exactRuntimeMethod": method,
            "methodAliasLabels": all_labels,
            "selectedCatalogLabel": label,
            "catalogSteps": steps,
            "primaryStep": clone(primary_step),
            "runtimeMethodEvidence": {
                "source": method_info.get("source"),
                "line": method_info.get("line"),
                "signatureRaw": method_info.get("signatureRaw"),
                "qualification": qualification,
                "listedIn": runtime_method.get("listedIn") or [],
                "v2CatalogListed": bool(runtime_method.get("v2CatalogListed")),
                "runtimeGroups": [key for key, names in groups.items() if method in names],
            },
            "directorAvailability": {
                "scope": "Director M4/M5 validates people actions only; pet actions are runtime-review only.",
                "inV2CatalogPersonActions": action in catalog_actions,
                "directorContextLabels": context_labels,
                "directorContextAvailable": bool(context_labels),
                "m3RuntimeVerification": verified.get(action),
                "unverifiedInteraction": action in unverified,
                "catalogVisualStatus": (entry.get("review") or {}).get("visualStatus"),
                "explicitVisualApprovalRecords": (entry.get("review") or {}).get("explicitVisualApprovalRecords") or [],
            },
            "neededTargetOrProp": requirements,
            "setupFromActionCatalog": setup,
            "characterCoverage": [item["id"] for item in CHARACTER_PLAN],
            "durationHint": {
                "seconds": hint,
                "source": "v2/data/scene-library.json durationHint (step-count hint 1.2 + 0.18 * steps)",
                "usedForMeasurement": False,
            },
            "problems": problems,
        })
    return matrix


def build_tasks(matrix: dict) -> list:
    tasks = []
    for row in matrix:
        if row["status"] == "unsupported":
            continue
        for character in CHARACTER_PLAN:
            config_path = (ROOT / "configs" / (character["id"] + ".json")).is_file()
            setup = clone(row["setupFromActionCatalog"])
            requirement = row["neededTargetOrProp"]
            if requirement.get("seatProp"):
                setup["seatProp"] = clone(requirement["seatProp"])
            for variant, steps in (
                ("primary-action", [clone(row["primaryStep"])]),
                ("catalog-demo-row", clone(row["catalogSteps"])),
            ):
                tasks.append({
                    "id": f"{row['action']}|{character['id']}|{variant}",
                    "action": row["action"],
                    "label": row["selectedCatalogLabel"],
                    "variant": variant,
                    "method": row["exactRuntimeMethod"],
                    "characterId": character["id"],
                    "characterRole": character["role"],
                    "configPath": ("/configs/" + character["id"] + ".json") if config_path else None,
                    "steps": steps,
                    "setup": setup,
                    "requirements": clone(requirement),
                    "libraryHintSeconds": row["durationHint"]["seconds"],
                })
    return tasks


# --------------------------------------------------------------------------- #
# Headless browser probe                                                      #
# --------------------------------------------------------------------------- #

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def guess_type(self, path):
        if path.endswith(".js"):
            return "text/javascript"
        if path.endswith(".json"):
            return "application/json"
        if path.endswith(".html"):
            return "text/html; charset=utf-8"
        return super().guess_type(path)


def find_chrome() -> str | None:
    for value in (os.environ.get("CHROME_BIN"), os.environ.get("CHROME")):
        if value and Path(value).is_file():
            return value
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for candidate in candidates:
        if Path(candidate).is_file():
            return candidate
    for name in ("chrome", "google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def parse_chrome_stdout(stdout: str):
    lines = [line for line in stdout.splitlines() if line.strip()]
    if not lines:
        return None, "chrome_run.py printed no result"
    try:
        value = json.loads(lines[-1])
    except ValueError as error:
        return None, "chrome_run.py result is not JSON: " + str(error)
    if isinstance(value, str):
        try:
            return json.loads(value), None
        except ValueError as error:
            return None, "window.__m5ActionReview is not JSON: " + str(error)
    return value, None


def run_browser_probe(plan_path: Path, chrome: str | None):
    log_path = EVIDENCE / "browser-errors.txt"
    network_path = EVIDENCE / "browser-network.json"
    for path in (log_path, network_path):
        if path.exists():
            path.unlink()
    report = {
        "chrome": chrome,
        "offlineChromeFlag": True,
        "page": "/tools/m5_action_review.html",
        "plan": "/evidence/m5-1-actions/review-plan.json",
        "exitCode": None,
        "seconds": None,
        "pageErrors": [],
        "externalRequests": [],
        "result": None,
        "error": None,
        "ok": False,
    }
    if not chrome:
        report["error"] = "no Chrome/Chromium executable found (CHROME_BIN, CHROME or standard paths)"
        return report

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/tools/m5_action_review.html?plan=/evidence/m5-1-actions/review-plan.json"
    report["url"] = url.replace(str(port), "<loopback-port>")
    command = [
        sys.executable, str(TOOLS / "chrome_run.py"), url,
        "--chrome", chrome, "--wait", "DONE,ERROR", "--fail-on-error",
        "--eval", "JSON.stringify(window.__m5ActionReview)", "--timeout", "300",
        "--size", "1024x768", "--offline", "--log", str(log_path),
        "--network-log", str(network_path),
    ]
    started = time.time()
    try:
        done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=330)
        report["exitCode"] = done.returncode
        report["stderr"] = done.stderr.strip()[:2000]
        report["result"], parse_error = parse_chrome_stdout(done.stdout)
        if parse_error:
            report["error"] = parse_error
    except subprocess.TimeoutExpired as error:
        report["error"] = "browser harness timeout: " + str(error)
    except OSError as error:
        report["error"] = "browser harness could not start: " + str(error)
    finally:
        report["seconds"] = round(time.time() - started, 2)
        server.shutdown()
        server.server_close()

    report["pageErrors"] = log_path.read_text(encoding="utf-8").splitlines() if log_path.is_file() else []
    if network_path.is_file():
        try:
            report["externalRequests"] = read_json(network_path)
        except (OSError, ValueError) as error:
            report["externalRequests"] = [{"invalidNetworkLog": str(error)}]
    else:
        report["externalRequests"] = [{"error": "no network log"}]
    result = report.get("result") or {}
    report["documentTitle"] = result.get("title")
    report["measurementCount"] = len(result.get("measurements") or [])
    report["failureCount"] = len(result.get("failures") or [])
    report["ok"] = bool(
        report["exitCode"] == 0 and not report["error"] and not report["pageErrors"]
        and not report["externalRequests"] and result.get("status") == "DONE"
        and report["measurementCount"] > 0 and report["failureCount"] == 0
    )
    if not report["ok"] and not report["error"]:
        report["error"] = (
            "browser probe not accepted: exit=" + str(report["exitCode"]) +
            " title=" + str(report.get("documentTitle")) +
            " pageErrors=" + str(len(report["pageErrors"])) +
            " external=" + str(len(report["externalRequests"]))
        )
    return report


# --------------------------------------------------------------------------- #
# Optional verification videos through the existing reel.py                   #
# --------------------------------------------------------------------------- #

NPX_SHIM_SOURCE = r'''// Generated by tools/m5_action_review.py. reel.py calls `npx` without the
// .CMD suffix; CreateProcess on Windows cannot resolve that name by itself.
using System;
using System.Diagnostics;
using System.Linq;
internal static class NpxShim {
  private static string Q(string s) { return "\"" + s.Replace("\"", "\\\"") + "\""; }
  private static int Main(string[] args) {
    var start = new ProcessStartInfo {
      FileName = "cmd.exe",
      Arguments = "/d /c npx.cmd " + string.Join(" ", args.Select(Q)),
      UseShellExecute = false, CreateNoWindow = true,
      RedirectStandardOutput = true, RedirectStandardError = true
    };
    try {
      using (var p = Process.Start(start)) {
        if (p == null) return 1;
        p.OutputDataReceived += (_, e) => { if (e.Data != null) Console.Out.WriteLine(e.Data); };
        p.ErrorDataReceived += (_, e) => { if (e.Data != null) Console.Error.WriteLine(e.Data); };
        p.BeginOutputReadLine(); p.BeginErrorReadLine(); p.WaitForExit(); p.WaitForExit();
        return p.ExitCode;
      }
    } catch (Exception e) { Console.Error.WriteLine("npx shim: " + e.Message); return 1; }
  }
}
'''

SH_SHIM_SOURCE = r'''// Generated by tools/m5_action_review.py. tools/chrome.sh only prints the
// Chrome path; this shim supplies that one value when a POSIX shell is absent.
using System;
internal static class ShShim {
  private static int Main(string[] args) {
    var chrome = Environment.GetEnvironmentVariable("CHROME");
    if (string.IsNullOrEmpty(chrome)) {
      Console.Error.WriteLine("no Chrome/Chromium found - set CHROME");
      return 1;
    }
    Console.WriteLine(chrome);
    return 0;
  }
}
'''


def find_csc() -> str | None:
    root = os.environ.get("WINDIR", r"C:\Windows")
    for name in ("Microsoft.NET\\Framework64\\v4.0.30319\\csc.exe",
                 "Microsoft.NET\\Framework\\v4.0.30319\\csc.exe"):
        candidate = Path(root) / name
        if candidate.is_file():
            return str(candidate)
    return None


def ensure_shim(bin_dir: Path, stem: str, source: str, compile: bool = True):
    """Return (path, note). On POSIX the shim is not used."""
    exe = bin_dir / (stem + ".exe")
    src = bin_dir / (stem + "_shim.cs")
    if not compile:
        return (str(exe) if exe.is_file() else None, "POSIX: native executables used")
    src.write_text(source, encoding="utf-8")
    csc = find_csc()
    if not csc:
        return (str(exe) if exe.is_file() else None, "csc.exe not found; existing shim used" if exe.is_file() else "csc.exe not found")
    done = subprocess.run([csc, "/nologo", "/out:" + str(exe), str(src)],
                          cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=120)
    if done.returncode != 0 or not exe.is_file():
        return (None, "shim compile failed: " + (done.stderr.strip()[:300] or done.stdout.strip()[:300]))
    return (str(exe), "compiled with local csc.exe")


def ffprobe_meta(path: Path):
    executable = shutil.which("ffprobe")
    if not executable:
        return {"error": "ffprobe not found in PATH"}
    command = [executable, "-v", "error", "-show_entries",
               "format=duration,size,format_name:stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames",
               "-of", "json", str(path)]
    try:
        done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"error": "ffprobe failed: " + str(error)}
    if done.returncode != 0:
        return {"error": "ffprobe exit " + str(done.returncode) + ": " + done.stderr.strip()[:300]}
    try:
        return json.loads(done.stdout)
    except ValueError as error:
        return {"error": "ffprobe JSON invalid: " + str(error)}


def artifact_record(path: Path, relative: str):
    data = path.read_bytes()
    return {
        "path": relative,
        "bytes": len(data),
        "sha256": sha256_bytes(data),
        "ffprobe": ffprobe_meta(path),
    }


def build_videos(chrome: str | None):
    work = EVIDENCE / "reel-work"
    videos = EVIDENCE / "videos"
    log = EVIDENCE / "reel-log.txt"
    clean_dir(work)
    clean_dir(videos)
    report = {
        "tool": "tools/reel.py",
        "command": ["python", "tools/reel.py", "young_man", "--only", ",".join(VIDEO_LABELS),
                    "-o", "evidence/m5-1-actions/reel-work", "--render", "--clips"],
        "labels": VIDEO_LABELS,
        "offlineEnvironment": True,
        "hyperframesVersion": HYPERFRAMES_EXPECTED,
        "windowsShims": {},
        "exitCode": None,
        "ok": False,
        "error": None,
        "movie": None,
        "clips": [],
        "clipCount": 0,
        "log": "evidence/m5-1-actions/reel-log.txt",
    }
    env = dict(os.environ)
    env.update({
        "HYPERFRAMES_VERSION": HYPERFRAMES_EXPECTED,
        "HYPERFRAMES_NO_TELEMETRY": "1",
        "DO_NOT_TRACK": "1",
        "npm_config_offline": "true",
        "npm_config_prefer_offline": "true",
        "npm_config_no_audit": "true",
        "npm_config_update_notifier": "false",
    })
    if not chrome:
        report["error"] = "no Chrome/Chromium executable found; reel.py read_timings() needs Chrome"
        write_json(EVIDENCE / "video-report.json", report)
        return report

    env["CHROME"] = chrome
    env["CHROME_BIN"] = chrome
    if os.name == "nt":
        bin_dir = EVIDENCE / "bin"
        bin_dir.mkdir(parents=True, exist_ok=True)
        npx_path, npx_note = ensure_shim(bin_dir, "npx", NPX_SHIM_SOURCE)
        sh_path, sh_note = ensure_shim(bin_dir, "sh", SH_SHIM_SOURCE)
        report["windowsShims"] = {"npx.exe": npx_note, "sh.exe": sh_note}
        git_bins = [Path(os.environ.get("GIT_BIN", r"C:\Program Files\Git\bin")),
                    Path(r"C:\Program Files\Git\usr\bin")]
        prefixes = [str(item) for item in git_bins if (item / "sh.exe").is_file()]
        prefixes.append(str(bin_dir))
        env["PATH"] = os.pathsep.join(prefixes + [env.get("PATH", "")])
        if not npx_path:
            report["error"] = "npx shim unavailable; reel.py cannot invoke npx on Windows: " + npx_note
            write_json(EVIDENCE / "video-report.json", report)
            return report
    if shutil.which("npx", path=env.get("PATH")) is None:
        report["error"] = "npx not found in PATH; HyperFrames render unavailable"
        write_json(EVIDENCE / "video-report.json", report)
        return report

    command = [sys.executable, str(TOOLS / "reel.py"), "young_man",
               "--only", ",".join(VIDEO_LABELS), "-o", str(work),
               "--render", "--clips"]
    started = time.time()
    try:
        done = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=900)
        report["exitCode"] = done.returncode
        report["seconds"] = round(time.time() - started, 2)
        log.write_text(
            "COMMAND: " + " ".join(command) + "\n\nSTDOUT:\n" + done.stdout + "\n\nSTDERR:\n" + done.stderr,
            encoding="utf-8",
        )
        report["stdoutTail"] = done.stdout.strip()[-1200:]
        report["stderrTail"] = done.stderr.strip()[-1200:]
        movie = work / "reel-young_man" / "reel-young_man.mp4"
        if done.returncode == 0 and movie.is_file():
            target = videos / "verification-reel-young_man.mp4"
            shutil.copy2(movie, target)
            report["movie"] = artifact_record(target, "evidence/m5-1-actions/videos/" + target.name)
            clips_src = work / "reel-young_man" / "clips"
            if clips_src.is_dir():
                for clip in sorted(clips_src.glob("*.mp4")):
                    destination = videos / "clips" / clip.name
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(clip, destination)
                    report["clips"].append(artifact_record(
                        destination, "evidence/m5-1-actions/videos/clips/" + destination.name))
            report["clipCount"] = len(report["clips"])
            report["ok"] = True
        else:
            report["error"] = (
                "reel.py exit " + str(done.returncode) + "; movie " + ("missing" if not movie.is_file() else "present")
                + "; " + (done.stderr.strip().splitlines() or ["no stderr"])[-1][:300]
            )
    except subprocess.TimeoutExpired as error:
        report["error"] = "reel.py timeout after 900 s: " + str(error)
    except OSError as error:
        report["error"] = "reel.py could not start: " + str(error)

    write_json(EVIDENCE / "video-report.json", report)
    return report


# --------------------------------------------------------------------------- #
# Report assembly                                                             #
# --------------------------------------------------------------------------- #

def version_report(browser_report: dict, videos: dict):
    runtime_text = (ROOT / "runtime" / "index.js").read_text(encoding="utf-8")
    gsap_text = (ROOT / "vendor" / "gsap-3.15.1.min.js").read_text(encoding="utf-8")
    reel_text = (TOOLS / "reel.py").read_text(encoding="utf-8")
    runtime_match = re.search(r"export const VERSION\s*=\s*'([^']+)'", runtime_text)
    gsap_match = re.search(r"GSAP\s+(\d+\.\d+\.\d+)", gsap_text)
    hf_match = re.search(r"HYPERFRAMES_VERSION',\s*'([^']+)'", reel_text)
    browser_result = browser_report.get("result") or {}
    browser_runtime = browser_result.get("runtime") or {}
    versions = {
        "runtime": {
            "expected": RUNTIME_EXPECTED,
            "fromRuntimeModule": runtime_match.group(1) if runtime_match else None,
            "fromBrowserModule": browser_runtime.get("moduleVersion"),
        },
        "gsap": {
            "expected": GSAP_EXPECTED,
            "fromVendorFile": gsap_match.group(1) if gsap_match else None,
            "fromBrowser": browser_runtime.get("gsapVersion"),
        },
        "hyperframes": {
            "expected": HYPERFRAMES_EXPECTED,
            "fromReelTool": hf_match.group(1) if hf_match else None,
            "fromVideoRun": videos.get("hyperframesVersion"),
        },
    }
    problems = []
    for key, expected in (("runtime", RUNTIME_EXPECTED), ("gsap", GSAP_EXPECTED),
                          ("hyperframes", HYPERFRAMES_EXPECTED)):
        values = [value for name, value in versions[key].items() if name != "expected" and value]
        for value in values:
            if value != expected:
                problems.append(f"{key}: expected {expected}, found {value}")
    return versions, problems


def aggregate(matrix: list, measurements: list, browser_failures: list):
    by_action = []
    for row in matrix:
        action = row["action"]
        own = [item for item in measurements if item.get("action") == action]
        per_character = {}
        for character in row["characterCoverage"]:
            items = [item for item in own if item.get("characterId") == character]
            per_character[character] = {
                "primaryActionSeconds": next(
                    (item["durationSeconds"] for item in items if item.get("variant") == "primary-action"), None),
                "catalogDemoRowSeconds": next(
                    (item["durationSeconds"] for item in items if item.get("variant") == "catalog-demo-row"), None),
                "methodFound": all(bool(item.get("methodFound")) for item in items) if items else None,
            }
        failed = [item for item in browser_failures if item.get("action") == action]
        by_action.append({
            "action": action,
            "exactRuntimeMethod": row["exactRuntimeMethod"],
            "status": "runtime-verified / visual-pending" if row["status"] != "unsupported" and own and not failed else row["status"],
            "perCharacterMeasuredDurations": per_character,
            "measurementCount": len(own),
            "failedMeasurements": failed,
            "catalogLabels": row["methodAliasLabels"],
            "neededTargetOrProp": row["neededTargetOrProp"],
            "directorAvailability": row["directorAvailability"],
        })
    return by_action


def finish(report: dict, browser_report: dict, videos: dict, version_problems: list,
           unsupported_rows: list) -> int:
    browser_ok = bool(browser_report.get("ok"))
    video_ok = bool(videos.get("ok"))
    hard_failure = bool(version_problems or unsupported_rows or report.get("fatal"))
    overall_ok = browser_ok and video_ok and not hard_failure
    report["status"] = ("runtime-verified / visual-pending" if overall_ok else
                        "PARTIAL: runtime-verified / visual-pending" if browser_ok else "FAILED")
    report["counts"] = {
        "requestedActions": len(REQUESTED_ACTIONS),
        "matrixRows": len(report.get("reviewMatrix") or report.get("matrix") or []),
        "browserMeasurements": len(report.get("measurements") or []),
        "browserFailures": len(report.get("failedMeasurements") or []),
        "unsupportedRows": len(unsupported_rows),
        "visualApprovedRows": 0,
        "explicitVisualApprovalRecords": 0,
        "verificationVideos": 1 if videos.get("movie") else 0,
        "verificationClips": videos.get("clipCount") or 0,
    }
    report["acceptance"] = {
        "visualApproved": False,
        "userAccepted": False,
        "claim": "Runtime duration evidence only. Not a visual or user acceptance result.",
        "approvalRecordFound": False,
    }
    report["browser"] = browser_report
    report["videos"] = videos
    report["versionProblems"] = version_problems
    report["unsupportedRows"] = unsupported_rows
    report["failedRows"] = list(report.get("failedMeasurements") or []) + [
        {"action": item["action"], "reason": item["reason"]} for item in unsupported_rows]
    write_json(QA_FILE, report)
    print(json.dumps({
        "status": report["status"],
        "measurements": report["counts"]["browserMeasurements"],
        "failures": report["counts"]["browserFailures"],
        "unsupported": len(unsupported_rows),
        "videos": report["counts"]["verificationVideos"],
        "clips": report["counts"]["verificationClips"],
        "evidence": str(QA_FILE.relative_to(ROOT)).replace("\\", "/"),
    }, ensure_ascii=False))
    return 0 if overall_ok else 2


def fatal_report(message: str) -> int:
    report = {
        "schemaVersion": SCHEMA_VERSION,
        "tool": "tools/m5_action_review.py",
        "toolVersion": TOOL_VERSION,
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "FAILED",
        "fatal": message,
        "acceptance": {"visualApproved": False, "userAccepted": False,
                       "claim": "Runtime duration evidence only. Not a visual or user acceptance result."},
    }
    return finish(report, {"ok": False, "error": message},
                  {"ok": False, "error": message}, [message], [])


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    try:
        paths = {
            "action_catalog": ROOT / "tools" / "action-catalog.json",
            "scene_library": ROOT / "v2" / "data" / "scene-library.json",
            "v2_catalog": ROOT / "v2" / "data" / "catalog.json",
            "m5_action_catalog": ROOT / "evidence" / "m5-action-catalog.json",
        }
        for path in paths.values():
            if not path.is_file():
                return fatal_report("missing required source: " + str(path.relative_to(ROOT)))
        catalog, library, v2_catalog, evidence = (read_json(path) for path in paths.values())

        characters = verify_characters(v2_catalog)
        character_problems = [item["id"] for item in characters
                              if not item["inV2CatalogPeople"] or not item["sourceFilesExist"]]

        matrix = build_matrix(catalog, library, v2_catalog, evidence)
        tasks = build_tasks(matrix)
        plan = {
            "meta": {
                "toolVersion": TOOL_VERSION,
                "schemaVersion": SCHEMA_VERSION,
                "runtimeVersionExpected": RUNTIME_EXPECTED,
                "durationRule": "runtime sequence() -> GSAP timeline.duration(); defaultDuration not used",
            },
            "tasks": tasks,
        }
        write_json(EVIDENCE / "review-plan.json", plan)

        versions, version_problems = version_report({"result": {}}, {"hyperframesVersion": HYPERFRAMES_EXPECTED})
        version_problems += ["character id missing from catalog/source: " + item for item in character_problems]

        browser_report = run_browser_probe(EVIDENCE / "review-plan.json", find_chrome())
        browser_result = browser_report.get("result") or {}
        final_versions, final_version_problems = version_report(browser_report, {"hyperframesVersion": HYPERFRAMES_EXPECTED})
        version_problems = final_version_problems + ["character id missing from catalog/source: " + item for item in character_problems]

        videos = build_videos(browser_report.get("chrome"))

        measurements = browser_result.get("measurements") or []
        browser_failures = browser_result.get("failures") or []
        unsupported_rows = [{"action": row["action"], "reason": "; ".join(row["problems"])}
                            for row in matrix if row["status"] == "unsupported"]
        by_action = aggregate(matrix, measurements, browser_failures)

        report = {
            "schemaVersion": SCHEMA_VERSION,
            "tool": "tools/m5_action_review.py",
            "toolVersion": TOOL_VERSION,
            "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "purpose": "Measure real runtime action durations and record honest M5.1 Action Review evidence.",
            "claim": "Definition and duration evidence only; no visual or user acceptance.",
            "offline": {
                "measurement": "Chrome run with --offline; only a loopback HTTP file server is used.",
                "video": "reel.py invoked with npm offline flags and pinned HyperFrames 0.9.52.",
                "externalNetwork": False,
            },
            "versions": final_versions,
            "sources": source_digests(),
            "sourceManifestDigest": evidence.get("sourceManifestDigest"),
            "runtimeVersion": RUNTIME_EXPECTED,
            "hyperframesVersion": HYPERFRAMES_EXPECTED,
            "gsapVersion": GSAP_EXPECTED,
            "approvalPolicy": {
                "explicitApprovalRecords": (evidence.get("reviewPolicy") or {}).get("visualApprovalRecords") or [],
                "visualApprovedCount": 0,
                "rule": "runtime-verified does not imply visual approval; no approval record exists",
            },
            "limitations": [
                "Director M4/M5 validates people actions only; pet actions are runtime-review only.",
                "All 24 requested actions are people actions; none is visually approved.",
                "timeline.duration() is a technical runtime measurement, not a judgement of visual quality.",
                "durationHint/defaultDuration=1.38 is a step-count hint from v2_scene_data.py and was never used as a measurement.",
            ],
            "characters": characters,
            "reviewMatrix": matrix,
            "byAction": by_action,
            "measurements": measurements,
            "failedMeasurements": browser_failures,
            "reviewPlan": "evidence/m5-1-actions/review-plan.json",
            "durationSource": "GSAP timeline.duration() from runtime/index.js sequence(rig, steps)",
        }
        return finish(report, browser_report, videos, version_problems, unsupported_rows)
    except Exception as error:  # always leave an honest QA artifact
        return fatal_report("unhandled tool error: " + repr(error))


if __name__ == "__main__":
    raise SystemExit(main())
