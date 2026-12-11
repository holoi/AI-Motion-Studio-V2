# CHATGPT HANDOFF ADDENDUM — RECOVERY-04

- Date: 2026-12-04
- Base package: `docs/qa/recovery-03-audit/CHATGPT_HANDOFF.md` (preserved, not overwritten)
- This addendum: `docs/qa/recovery-04-evidence-verification/CHATGPT_HANDOFF_ADDENDUM.md`

## What changed since RECOVERY-03 handoff
1. **speak/point rechecked**: Current workspace produces running timelines and changing SVG attributes/screenshots for `speak` and `point` (seek 0/25/50/75/100%, plus playback captures). RECOVERY-03 had identical 400/1200 screenshot hashes for these actions - anomaly recorded; cause not verified. Conclusion remains **TECHNICAL PARTIAL, VISUAL/USER NOT VERIFIED**.
2. **M5.14 audited read-only**: Validator implements per-foot classification, hysteresis, geometric heel/mid/toe proxies, net+cumulative drift, interval-based support metrics. Raw JSON confirms all 6 runs `sensitivity.stable=False` across 0.5/1.0/1.5px. Status remains **PARTIAL/UNSTABLE**.
3. **M5.12/M5.13 rechecked**: M5.12 grid uniform 60 FPS but has supplemental endpoint sample (0.00333s interval) - reporting caveat added. M5.13 remains tolerance-sensitive.
4. **Docs reconciled**: PROJECT_STATUS control chars fixed; M5.14 docs reconciled to reflect implemented-but-unstable reality. Originals saved in `pre-reconcile/`.
5. **Patch normalized**: UTF-8 copy created as `hotfix-recovery-source.utf8.patch`; original UTF-16LE patch preserved.

## Status (no upgrades to PASS)
| Item | Status |
|---|---|
| M5.12 | PARTIAL (sampling grid PASS, endpoint caveat; visual/user pending) |
| M5.13 | PARTIAL (tolerance-sensitive) |
| M5.14 | PARTIAL/UNSTABLE (all runs stable=false) |
| speak/point | TECHNICAL PARTIAL; VISUAL/USER NOT VERIFIED |
| happy/sad/angry/surprised | TECHNICAL PARTIAL after play fix; VISUAL/USER NOT VERIFIED |
| neutral | NOT_IMPLEMENTED/MISSING_IN_UI (human expression catalog/runtime path) |

## Evidence
See `MANIFEST.json` and files in `docs/qa/recovery-04-evidence-verification/`.
