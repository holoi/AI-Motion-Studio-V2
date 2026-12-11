"""M5.14 — Contact validator correction (QA-only).

Reads only docs/qa/m5-12/runtime-motion-probe.json.
Writes docs/qa/m5-14/contact-validator-correction.json.

Fixes M5.13 validator issues:
- independent per-foot L/R classification
- parameterized velocity thresholds
- proper hysteresis/state machine (enter/exit persistence)
- material anchor tracking heel/mid/toe from foot geometry
- net vs cumulative absolute drift
- correct duration/ratio from actual time intervals
- double-support/flight from per-foot states

No runtime/gait changes. No overwrite of M5.12/M5.13 evidence.
"""
from __future__ import annotations

import json
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
SRC = WS / "docs" / "qa" / "m5-12" / "runtime-motion-probe.json"
OUT_DIR = WS / "docs" / "qa" / "m5-14"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "contact-validator-correction.json"

GROUND_Y = 312.3404
TOLERANCES = [0.5, 1.0, 1.5]
DEFAULT_CFG = {
    "tolerance_px": 1.0,
    "vy_enter": 50.0,   # px/s, max abs vy to allow contact entry
    "vy_exit": 30.0,    # px/s, abs vy above this favors airborne exit
    "penetrate_vy": 20.0,  # px/s, downward vy with below-ground can indicate penetration
    "persist_enter": 3,
    "persist_exit": 3,
}


def load_probe():
    return json.loads(SRC.read_text(encoding="utf-8"))


def foot_keys(foot):
    return ("soleL", "left") if foot == "L" else ("soleR", "right")


def sole_y(frame, foot):
    return float(frame[foot_keys(foot)[0]]["y"])


def rect(frame, foot):
    r = frame[foot_keys(foot)[1]]
    return {"l": float(r["l"]), "r": float(r["r"]), "t": float(r["t"]), "b": float(r["b"])}


def anchor_x(frame, foot, anchor):
    r = rect(frame, foot)
    if anchor == "heel":
        # Heel is trailing edge relative to body: for left/right use left edge as heel proxy.
        # This is a geometric material anchor on foot rectangle; documented as proxy.
        return r["l"]
    if anchor == "toe":
        return r["r"]
    if anchor == "mid":
        return (r["l"] + r["r"]) / 2.0
    raise ValueError(anchor)


def vertical_velocity(prev_frame, curr_frame, foot):
    dt = float(curr_frame["time_s"]) - float(prev_frame["time_s"])
    if dt <= 0:
        return 0.0
    return (sole_y(curr_frame, foot) - sole_y(prev_frame, foot)) / dt


def classify_raw(vy, delta_y, cfg):
    tol = cfg["tolerance_px"]
    vy_enter = cfg["vy_enter"]
    vy_exit = cfg["vy_exit"]
    penetrate_vy = cfg["penetrate_vy"]
    # Penetration: clearly below ground tolerance
    if delta_y > tol:
        return "penetrating"
    # Near ground band: contact if motion is not fast
    if -tol <= delta_y <= tol:
        if abs(vy) <= vy_enter:
            return "contact"
        # fast upward/downward while near band: treat as uncertain/airborne by vy
        if abs(vy) > vy_exit and delta_y < -tol * 0.5:
            return "airborne"
        return "contact" if abs(delta_y) <= min(0.75, tol) else "uncertain"
    # Above ground (delta_y < -tol)
    if vy > penetrate_vy:
        # moving downward quickly while above ground - not penetrating yet
        return "airborne"
    if abs(vy) > vy_exit:
        return "airborne"
    return "uncertain"


def raw_states(frames, foot, cfg):
    states = []
    for i, f in enumerate(frames):
        dy = sole_y(f, foot) - GROUND_Y
        if i == 0 and len(frames) > 1:
            vy = vertical_velocity(frames[0], frames[1], foot)
        elif i > 0:
            vy = vertical_velocity(frames[i - 1], f, foot)
        else:
            vy = 0.0
        states.append(classify_raw(vy, dy, cfg))
    return states


def apply_hysteresis(raw, cfg):
    enter_n = max(1, int(cfg["persist_enter"]))
    exit_n = max(1, int(cfg["persist_exit"]))
    if not raw:
        return []
    # initial state: first run meeting enter_n, else uncertain
    current = "uncertain"
    i = 0
    while i < len(raw):
        j = i
        while j < len(raw) and raw[j] == raw[i]:
            j += 1
        if (j - i) >= enter_n:
            current = raw[i]
            break
        i = j
    out = []
    pending = None
    pending_count = 0
    for st in raw:
        if st == current:
            pending = None
            pending_count = 0
            out.append(current)
            continue
        if pending == st:
            pending_count += 1
        else:
            pending = st
            pending_count = 1
        if pending_count >= exit_n:
            current = pending
            pending = None
            pending_count = 0
        out.append(current)
    return out


def collapse_runs(frames, states):
    runs = []
    if not frames:
        return runs
    start_idx = 0
    for i in range(1, len(states)):
        if states[i] != states[start_idx]:
            s = float(frames[start_idx]["time_s"])
            e = float(frames[i - 1]["time_s"])
            runs.append({
                "state": states[start_idx],
                "start_idx": start_idx,
                "end_idx": i - 1,
                "start_s": s,
                "end_s": e,
                "duration_s": max(0.0, e - s),
                "frame_count": i - start_idx,
            })
            start_idx = i
    s = float(frames[start_idx]["time_s"])
    e = float(frames[-1]["time_s"])
    runs.append({
        "state": states[start_idx],
        "start_idx": start_idx,
        "end_idx": len(frames) - 1,
        "start_s": s,
        "end_s": e,
        "duration_s": max(0.0, e - s),
        "frame_count": len(frames) - start_idx,
    })
    return runs


def intervals_from_runs(runs, state):
    return [r for r in runs if r["state"] == state]


def per_foot_analysis(frames, foot, cfg):
    raw = raw_states(frames, foot, cfg)
    final = apply_hysteresis(raw, cfg)
    runs = collapse_runs(frames, final)
    contacts = intervals_from_runs(runs, "contact")
    return {
        "foot": foot,
        "raw_counts": {s: raw.count(s) for s in ["contact", "airborne", "penetrating", "uncertain"]},
        "final_counts": {s: final.count(s) for s in ["contact", "airborne", "penetrating", "uncertain"]},
        "runs": runs,
        "contact_intervals": contacts,
        "contact_duration_s": sum(r["duration_s"] for r in contacts),
        "airborne_duration_s": sum(r["duration_s"] for r in runs if r["state"] == "airborne"),
        "penetrating_duration_s": sum(r["duration_s"] for r in runs if r["state"] == "penetrating"),
        "uncertain_duration_s": sum(r["duration_s"] for r in runs if r["state"] == "uncertain"),
    }


def slip_for_intervals(frames, foot, intervals, anchor="mid"):
    out = []
    for r in intervals:
        seg = frames[r["start_idx"]:r["end_idx"] + 1]
        if len(seg) < 2:
            out.append({
                "start_s": r["start_s"], "end_s": r["end_s"], "duration_s": r["duration_s"],
                "anchor": anchor, "net_displacement_px": 0.0, "cumulative_abs_drift_px": 0.0,
                "mean_abs_dx_px": 0.0, "p95_abs_dx_px": 0.0, "max_abs_dx_px": 0.0, "samples": 0,
            })
            continue
        xs = [anchor_x(f, foot, anchor) for f in seg]
        dxs = [xs[i] - xs[i - 1] for i in range(1, len(xs))]
        abs_dxs = [abs(d) for d in dxs]
        sorted_abs = sorted(abs_dxs)
        p95 = sorted_abs[min(len(sorted_abs) - 1, int(len(sorted_abs) * 0.95))] if sorted_abs else 0.0
        out.append({
            "start_s": r["start_s"], "end_s": r["end_s"], "duration_s": r["duration_s"],
            "anchor": anchor,
            "net_displacement_px": xs[-1] - xs[0],
            "cumulative_abs_drift_px": sum(abs_dxs),
            "mean_abs_dx_px": sum(abs_dxs) / len(abs_dxs),
            "p95_abs_dx_px": p95,
            "max_abs_dx_px": max(abs_dxs) if abs_dxs else 0.0,
            "samples": len(dxs),
        })
    # aggregate
    all_abs = []
    net = 0.0
    cum = 0.0
    dur = 0.0
    for r in out:
        net += r["net_displacement_px"]
        cum += r["cumulative_abs_drift_px"]
        dur += r["duration_s"]
        # reconstruct rough max contribution not needed; keep interval stats
    for r in intervals:
        seg = frames[r["start_idx"]:r["end_idx"] + 1]
        xs = [anchor_x(f, foot, anchor) for f in seg]
        all_abs.extend(abs(xs[i] - xs[i - 1]) for i in range(1, len(xs)))
    sorted_all = sorted(all_abs)
    p95_all = sorted_all[min(len(sorted_all) - 1, int(len(sorted_all) * 0.95))] if sorted_all else 0.0
    return {
        "anchor": anchor,
        "contact_duration_s": dur,
        "net_displacement_px": net,
        "cumulative_abs_drift_px": cum,
        "mean_abs_dx_px": (sum(all_abs) / len(all_abs)) if all_abs else 0.0,
        "p95_abs_dx_px": p95_all,
        "max_abs_dx_px": max(all_abs) if all_abs else 0.0,
        "intervals": out,
    }


def locomotion_window(run):
    w = run.get("walkWindow")
    if isinstance(w, dict) and "start_s" in w and "end_s" in w:
        return float(w["start_s"]), float(w["end_s"])
    # fallback: whole grid duration
    frames = [f for f in run.get("frames", []) if not f.get("isEndpoint")]
    if not frames:
        return 0.0, 0.0
    return float(frames[0]["time_s"]), float(frames[-1]["time_s"])


def frames_in_window(frames, start_s, end_s):
    return [f for f in frames if start_s - 1e-9 <= float(f["time_s"]) <= end_s + 1e-9]


def support_metrics(frames, left_states, right_states, start_s, end_s):
    idxs = [i for i, f in enumerate(frames) if start_s - 1e-9 <= float(f["time_s"]) <= end_s + 1e-9]
    if not idxs:
        return {
            "window_start_s": start_s, "window_end_s": end_s, "window_duration_s": max(0.0, end_s - start_s),
            "double_support_s": 0.0, "left_single_support_s": 0.0, "right_single_support_s": 0.0,
            "flight_s": 0.0, "other_s": 0.0,
            "double_support_ratio": 0.0, "single_support_ratio": 0.0, "flight_ratio": 0.0,
        }
    # accumulate duration by intervals between consecutive frames in window
    dur = {"double": 0.0, "left_single": 0.0, "right_single": 0.0, "flight": 0.0, "other": 0.0}
    for a, b in zip(idxs, idxs[1:]):
        dt = float(frames[b]["time_s"]) - float(frames[a]["time_s"])
        if dt < 0:
            continue
        l = left_states[a]
        r = right_states[a]
        l_contact = l == "contact"
        r_contact = r == "contact"
        l_air = l == "airborne"
        r_air = r == "airborne"
        if l_contact and r_contact:
            dur["double"] += dt
        elif l_contact and not r_contact:
            dur["left_single"] += dt
        elif r_contact and not l_contact:
            dur["right_single"] += dt
        elif l_air and r_air:
            dur["flight"] += dt
        else:
            dur["other"] += dt
    total = sum(dur.values())
    single = dur["left_single"] + dur["right_single"]
    ratio = lambda x: (x / total) if total > 0 else 0.0
    return {
        "window_start_s": start_s, "window_end_s": end_s, "window_duration_s": total,
        "double_support_s": dur["double"], "left_single_support_s": dur["left_single"],
        "right_single_support_s": dur["right_single"], "flight_s": dur["flight"], "other_s": dur["other"],
        "double_support_ratio": ratio(dur["double"]),
        "single_support_ratio": ratio(single),
        "flight_ratio": ratio(dur["flight"]),
    }


def analyze_run(name, run, cfg):
    frames = [f for f in run.get("frames", []) if not f.get("isEndpoint")]
    if not frames:
        return {"name": name, "error": "no grid frames"}
    L = per_foot_analysis(frames, "L", cfg)
    R = per_foot_analysis(frames, "R", cfg)
    l_states = collapse_expand(frames, L["runs"])
    r_states = collapse_expand(frames, R["runs"])
    w_start, w_end = locomotion_window(run)
    support = support_metrics(frames, l_states, r_states, w_start, w_end)
    # slip on locomotion window intervals only? compute on contact intervals intersecting window
    l_contacts_win = [r for r in L["contact_intervals"] if r["end_s"] >= w_start - 1e-9 and r["start_s"] <= w_end + 1e-9]
    r_contacts_win = [r for r in R["contact_intervals"] if r["end_s"] >= w_start - 1e-9 and r["start_s"] <= w_end + 1e-9]
    slip = {
        "L": {
            "heel": slip_for_intervals(frames, "L", l_contacts_win, "heel"),
            "mid": slip_for_intervals(frames, "L", l_contacts_win, "mid"),
            "toe": slip_for_intervals(frames, "L", l_contacts_win, "toe"),
        },
        "R": {
            "heel": slip_for_intervals(frames, "R", r_contacts_win, "heel"),
            "mid": slip_for_intervals(frames, "R", r_contacts_win, "mid"),
            "toe": slip_for_intervals(frames, "R", r_contacts_win, "toe"),
        },
    }
    return {
        "name": name,
        "duration_s": float(run.get("duration")),
        "grid_frames": len(frames),
        "window": {"start_s": w_start, "end_s": w_end},
        "config": cfg,
        "per_foot": {
            "L": {k: v for k, v in L.items() if k != "runs"},
            "R": {k: v for k, v in R.items() if k != "runs"},
        },
        "support_window": support,
        "foot_slip_window": slip,
    }


def collapse_expand(frames, runs):
    # expand runs to per-frame state array aligned to frames
    states = ["uncertain"] * len(frames)
    for r in runs:
        for i in range(r["start_idx"], r["end_idx"] + 1):
            if 0 <= i < len(states):
                states[i] = r["state"]
    return states


def main():
    probe = load_probe()
    runs = probe.get("runs", {})
    report = {
        "schema": "m5-14-contact-validator-correction/v1",
        "source": str(SRC.relative_to(WS)).replace("\\", "/"),
        "ground_y": GROUND_Y,
        "tolerances_px": TOLERANCES,
        "defaults": DEFAULT_CFG,
        "notes": [
            "QA-only validator correction; no runtime/gait changes.",
            "Per-foot L/R classified independently using soleY/rect geometry and vertical velocity.",
            "Hysteresis uses enter/exit persistence; uncertain is allowed when confidence is low.",
            "Material anchors are heel/mid/toe from foot rect x positions (geometry proxy).",
            "Slip reports net displacement and cumulative absolute drift per contact interval and aggregate.",
            "Double-support/flight computed from per-foot states over locomotion window when available.",
        ],
        "runs": {},
    }
    for name, run in runs.items():
        report["runs"][name] = {}
        for tol in TOLERANCES:
            cfg = dict(DEFAULT_CFG)
            cfg["tolerance_px"] = tol
            report["runs"][name][f"tol_{tol:.1f}"] = analyze_run(name, run, cfg)
        # sensitivity summary
        base = report["runs"][name]["tol_1.0"]
        span = {}
        for foot in ["L", "R"]:
            vals = [report["runs"][name][f"tol_{t:.1f}"]["per_foot"][foot]["contact_duration_s"] for t in TOLERANCES]
            span[foot] = {"contact_duration_s": {str(t): v for t, v in zip(TOLERANCES, vals)}, "span_s": max(vals) - min(vals)}
        ds_vals = [report["runs"][name][f"tol_{t:.1f}"]["support_window"]["double_support_ratio"] for t in TOLERANCES]
        report["runs"][name]["sensitivity"] = {
            "per_foot_contact_span_s": span,
            "double_support_ratio": {str(t): v for t, v in zip(TOLERANCES, ds_vals)},
            "double_support_ratio_span": max(ds_vals) - min(ds_vals),
            "stable": (span["L"]["span_s"] <= 0.05 and span["R"]["span_s"] <= 0.05 and (max(ds_vals)-min(ds_vals)) <= 0.05),
        }

    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(str(OUT))


if __name__ == "__main__":
    main()
