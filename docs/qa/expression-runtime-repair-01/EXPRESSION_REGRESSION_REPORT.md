# EXPRESSION REGRESSION REPORT — EXPRESSION RUNTIME REPAIR 01

**Date:** 2026-12-04  
**Pages tested separately:** Character Library (`/v2/library.html`), Character Builder (`/v2/builder.html`), Scene Studio (`/v2/scene.html`).  
**Viewport:** 1440×1000.  
**Rule:** Library results are not used to conclude Builder, Builder results are not used to conclude Library, and Scene results are not used to conclude either.

## 1. Method

- Browser automation: `tools/chrome_run.py` with Chrome at `C:/Program Files/Google/Chrome/Application/chrome.exe`, QA server `http://127.0.0.1:8300`, `--offline`, `--network-log`, `--log`.
- Each snapshot reads live rig state (`rig.s`), active expression buttons, preview-timeline activity, and status text.
- Screenshots were captured at the same viewport and page state.
- Neutral is judged by exact face-channel equality and a 0-diff face crop, not by an image hash alone.
- Full-page image differences outside the face are reported but not used as expression proof.

## 2. Character Library

### 2.1 Five expressions per rig

| Rig | neutral | happy | sad | angry | surprised | neutral-after | Active state | Buttons enabled |
|---|---|---|---|---|---|---|---|---|
| Default (plain adult) | exact | distinct | distinct | distinct | distinct | exact | 5/5 correct | 5/5 |
| QA Anthropomorphic Capybara | exact | distinct | distinct | distinct | distinct | exact | 5/5 correct | 5/5 |
| Dog (golden puppy) | exact | distinct | distinct | distinct | distinct | exact | 5/5 correct | 5/5 |
| Cat (grey tabby) | exact | distinct | distinct | distinct | distinct | exact | 5/5 correct | 5/5 |
| Rabbit | exact | distinct | distinct | distinct | distinct | exact | 5/5 correct | 5/5 |

Source: `capture/library-expressions.stdout.json`; screenshots `screenshots/after/library/`; DOM sample `dom/library-human-and-cat-face.json`.

The four expression states were pairwise unique for every rig. A face-crop comparison found actual differing face pixels and channel deltas for all expression pairs (`metrics/face-pixel-metrics.json`).

### 2.2 Transitions and timeline safety

| Test | Result | Evidence |
|---|---|---|
| neutral → happy → neutral | PASS — distinct then exact reset | `capture/library-transitions-postfix.stdout.json` |
| neutral → sad → neutral | PASS | same |
| neutral → angry → neutral | PASS | same |
| neutral → surprised → neutral | PASS | same |
| Chain A: neutral→happy→sad→angry→surprised→neutral | PASS — exact baseline | same |
| Chain B: reverse chain | PASS — exact baseline | same |
| Repeated happy selection | PASS — no accumulation | same |
| Three rapid expression changes | PASS — final reset exact | same |
| Old happy timeline then sad | PASS — final sad, not overwritten by old timeline | same |
| Expression change while action running | PASS — action stopped, body rest, new face applied | same |
| human happy → dog | PASS — dog neutral, no human expression leak | same |
| dog surprised → human | PASS — human neutral | same |
| final neutral | PASS — exact original face | same |

The pre-fix transition file was retained as `capture/library-transitions.stdout.json`. It contains the pre-fix `idle` failure. The post-fix run is `capture/library-transitions-postfix.stdout.json`; no old evidence was overwritten.

### 2.3 Six required actions with a held expression

Held expression: happy. All actions were clicked from the same happy state, allowed to finish, then compared with the happy baseline.

| Action | Face preserved | Active state | Body residual at end |
|---|---|---|---|
| idle | YES | happy | none |
| wave | YES | happy | none |
| nod | YES | happy | none |
| speak | YES | happy | none |
| point | YES | happy | none |
| cheer | YES | happy | none |

Source: `capture/library-transitions-postfix.stdout.json` (`actions`). A separate post-fix action-only run (`capture/library-actions-retest.stdout.json`) also passed all six and pet actions (`wagTail`, `sit`, `bark`) with the held pet happy face.

**Bug found and fixed during regression:** the pre-fix `idle` action ended with `matY: 0`, erasing the happy/sad eye state. Root cause was `#chop()` always reopening to zero. The fix reopens to `NGHI.matY`; all six actions passed afterward.

### 2.4 Expression interaction with actions

| Test | Result |
|---|---|
| Select expression while `wave` runs | PASS — action stops, body rest, expression applied |
| Run action after expression | PASS — action returns to expression face |
| Run `idle` twice with happy | PASS — repeated idle safe |
| Pet actions with held happy | PASS for `wagTail`, `sit`, `bark` |
| Neutral after action tests | PASS — exact baseline |

## 3. Character Builder

### 3.1 Five expressions per rig

| Mode / rig | neutral | happy | sad | angry | surprised | neutral-after | Active state | Buttons enabled |
|---|---|---|---|---|---|---|---|---|
| Human | exact | distinct | distinct | distinct | distinct | exact | 5/5 correct | 5/5 |
| Anthropomorphic capybara | exact | distinct | distinct | distinct | distinct | exact | 5/5 correct | 5/5 |
| Dog | exact | distinct | distinct | distinct | distinct | exact | 5/5 correct | 5/5 |
| Cat | exact | distinct | distinct | distinct | distinct | exact | 5/5 correct | 5/5 |
| Rabbit | exact | distinct | distinct | distinct | distinct | exact | 5/5 correct | 5/5 |

Source: `capture/builder-expressions.stdout.json`; screenshots `screenshots/after/builder/`; metrics `metrics/face-pixel-metrics.json`.

### 3.2 Builder-specific transitions and persistence

| Test | Result | Evidence |
|---|---|---|
| neutral → each expression → neutral | PASS for happy/sad/angry/surprised | `capture/builder-transitions.stdout.json` |
| Chain and rapid changes | PASS — `chainExact: true`, `rapidExact: true` | same |
| Expression change during `wave` | PASS — `stopped: true`, `bodyRest: true`, sad applied | same |
| Outfit change re-render | PASS — happy preserved after new rig mount | `config.afterConfig` |
| Hair change re-render | PASS — happy preserved after new rig mount | `config.afterHair` |
| New character (`newBtn`) | PASS — neutral, no old expression | `newReset` |
| Mode switch | PASS — neutral | `modeSwitchReset` |
| Species switch to cat | PASS — neutral | `speciesReset` |
| Final human neutral after switching back | PASS — active neutral, exact face | `capture/builder-pet-anthro-actions.stdout.json` |

### 3.3 Six required actions with happy

| Action | Face preserved | Active state | Body residual at end |
|---|---|---|---|
| idle | YES | happy | none |
| wave | YES | happy | none |
| nod | YES | happy | none |
| speak | YES | happy | none |
| point | YES | happy | none |
| cheer | YES | happy | none |

### 3.4 Pet and anthropomorphic action persistence

| Mode | Action | Face preserved | Active state | Evidence |
|---|---|---|---|---|
| Cat | `walk` | YES | happy | `capture/builder-pet-anthro-actions.stdout.json` |
| Anthropomorphic | `wave` | YES | happy | same |
| Anthropomorphic → neutral | — | exact neutral | neutral | same |

The earlier Builder transition run stopped with `Error: no action wagTail` because the test assumed a cat action ID that the Builder cat list does not expose. This was a test-selector error, not a page error. A focused continuation used the actual cat `walk` button and passed. The earlier file is retained; the focused file is the valid evidence for pet/anthro actions.

## 4. Scene Studio

| Test | Result | Evidence |
|---|---|---|
| Catalog contains happy/sad/angry/surprised | PASS | 12 moods listed, no neutral |
| Happy preview changes face and returns | PASS | `capture/scene-expressions-v2.stdout.json` |
| Sad preview changes face and returns | PASS | same |
| Angry preview changes face and returns | PASS | same |
| Surprised preview changes face and returns | PASS | same |
| Neutral in Scene | NOT EXPOSED — no UI/catalog entry | same |
| Action preview Play | PASS | `capture/scene-action-controls.stdout.json` |
| Action preview Pause | PASS — state held while paused | same |
| Action preview Resume/Play | PASS — state advanced | same |
| Action preview Restart | PASS — state restarted | same |

Scene catalog was not changed. Scene preview remains transient and is not used as proof of persistent Library/Builder behavior.

## 5. Playback evidence

The expression change is animated over 0.3 s. A measured happy transition was captured on both pages:

| Page | Frame | Elapsed | `matY` | `mayL/R` | `mieng` | `cuoi` |
|---|---|---:|---:|---:|---:|---:|
| Library | before | 0 ms | 0 | 0 | 0 | 0.35 |
| Library | frame 1 | 10 ms | 0.007 | 0.022 | 0.020 | 0.376 |
| Library | frame 2 | 302 ms | 0.18 | 0.55 | 0.50 | 1.00 |
| Library | frame 3 | 605 ms | 0.18 | 0.55 | 0.50 | 1.00 |
| Library | frame 4 | 997 ms | 0.18 | 0.55 | 0.50 | 1.00 |
| Builder | before | 0 ms | 0 | 0 | 0.10 | 0.60 |
| Builder | frame 1 | 25 ms | 0.037 | 0.112 | 0.182 | 0.682 |
| Builder | frame 2 | 344 ms | 0.18 | 0.55 | 0.50 | 1.00 |
| Builder | frame 3 | 643 ms | 0.18 | 0.55 | 0.50 | 1.00 |
| Builder | frame 4 | 1018 ms | 0.18 | 0.55 | 0.50 | 1.00 |

Screenshots: `screenshots/after/library/library-human-happy-playback-frame1..4.png`, `screenshots/after/builder/builder-human-happy-playback-frame1..4.png`. The screenshot files are supporting evidence; the measured state progression is the primary playback evidence.

## 6. Not tested / limits

- Expressions were not tested on every Library/Builder profile — only the five representative rigs.
- Not every action was combined with every expression. Six required actions on human, one pet action, and one anthropomorphic action were tested with happy.
- Unsupported-expression error UI was not exercised by a dedicated sample; all sampled rigs supported all five.
- Network logs are `[]` because the runs were offline; network traffic is **NOT VERIFIED**. Error logs are zero-byte files, which means no page error was captured by this harness, not a complete console transcript.
- The old Scene probe screenshots from the null-host run are retained but not used as proof.
- No visual verdict was submitted. No User Acceptance was submitted.

## 7. Regression conclusion

For the five sampled rigs, Library and Builder each independently satisfy the five-expression persistent behavior, exact neutral reset, active state, character/profile reset, stale-timeline protection, and required six-action regression.

**Technical result: PASS for the tested set.**  
**Final status: VISUAL REVIEW PENDING / USER ACCEPTANCE PENDING.**
