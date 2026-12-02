# UAT plan: #6 Detect a blink as a liveness signal (face_blink)

- **Issue:** #6 · **PR:** none yet (test-first: `/test` opens it after you pass) · **Spec:** [docs/specs/GH-6-face-blink-detector.md](../specs/GH-6-face-blink-detector.md)
- **Estimated time:** ~5 minutes

## Setup (local)
```bash
git fetch origin
git switch --detach origin/6-face-blink-detector   # detached: works even while the agent's worktree has the branch
make setup
make check                                         # lint + tests: should end with "38 passed"
python                                             # opens a Python shell for the cases below
# when done: exit() then git switch main
```
In the Python shell, first run:
```python
import math
from CHL_primitives import face_blink, FACE_DETECTORS, FACE_BLINK_OPENNESS
```
- Open: nothing. This is a library with no app.
- Test account(s): none. All values below are made-up openness numbers (0.0 = eyes fully closed, 1.0 = fully open).
- Feature flag: none.

## Test cases
| # | AC | Steps | Expected result | Pass? |
|---|---|---|---|---|
| 1 | AC1 | `face_blink(0.05, 0.05)` | `True` (both eyes closed) | [ ] |
| 2 | AC2 | `face_blink(0.9, 0.9)` | `False` (eyes open) | [ ] |
| 3 | AC3 | `face_blink(0.2, 0.2)`, then `face_blink(0.19, 0.19)` | `False` exactly at the threshold, `True` just below it | [ ] |
| 4 | AC4 | `face_blink(0.05, 0.9)`, then `face_blink(0.9, 0.05)` | `False` both times (a wink is not a blink) | [ ] |
| 5 | AC5 | `face_blink(math.nan, 0.05)`, then `face_blink(0.05, math.nan)` | `False` both times, no error (an eye that wasn't measured never fires) | [ ] |
| 6 | AC6 | `face_blink(-0.1, -0.1)`, then `face_blink(1.2, 1.2)` | `True`, then `False` (out-of-range values used as they are, no error) | [ ] |
| 7 | AC7 | `FACE_DETECTORS` | `{'face_blink': <function face_blink …>}`, only that one key | [ ] |
| 8 | AC8 | `FACE_BLINK_OPENNESS`, then open `CHL_primitives.py` and read the comment above it in the THRESHOLDS section | `0.2`, and the comment says clearly it is **provisional**, not yet based on real readings, to be confirmed before live use | [ ] |
| 9 | Edge (optional) | If you have real openness readings from your tracker (already converted to 0 = closed / 1 = open), try a few: open eyes, a blink, a squint, looking down | Matches what you did. Note only summary numbers on the issue, no face data | [ ] |
| 10 | AC9 Regression | `make check` from setup ends with `38 passed`; also in the shell: `from CHL_primitives import head_turn_left, hand_peace` then `head_turn_left(25.0, 0.0, 0.0)` and `hand_peace([False, True, True, False, False], False, True)` | All pass; both calls return `True` as before | [ ] |

## Not in scope for this test
- A whole blink across frames (open → closed → open): that's the challenge app's job.
- Converting a tracker's score to openness: the calling app does it.
- Choosing the final threshold value: 0.2 is provisional; confirming it is a later change with real readings.

## Agent pre-check
- **Fully verified by the agent:** no (protected area: detection logic and thresholds in `CHL_primitives.py`, so you test it yourself)
- **Needs a person:** yes (protected area; the provisional-threshold comment and any real readings need your judgement)
- **Verified at:** fce0c4c85f04f0cbe27dc07ee1d69e8252cd872b
- **Risk:** medium: a new detection primitive with a provisional threshold; no existing detector changed.
- **Undo:** revert the commit `fce0c4c` (no data to clean up); the app must not be using `face_blink` yet.
- Evidence (`make check`: 38 passed; `pytest -k face`: 8 passed; a Python run of cases 1–7 and 10 gave exactly the expected results):
  - AC1: `test_face_blink_fires_when_both_eyes_closed`; run: (0.05, 0.05) → True
  - AC2: `test_face_blink_false_when_eyes_open`; run: (0.9, 0.9) → False
  - AC3: `test_face_blink_false_at_threshold`; run: (0.2, 0.2) → False, (0.19, 0.19) → True
  - AC4: `test_face_blink_false_on_wink`; run: (0.05, 0.9) and (0.9, 0.05) → False
  - AC5: `test_face_blink_false_on_nan`; run: (nan, 0.05) → False
  - AC6: `test_face_blink_out_of_range_values`; run: (-0.1, -0.1) → True, (1.2, 1.2) → False
  - AC7: `test_face_registry_has_blink`; run: keys `['face_blink']`, maps to `face_blink`
  - AC8: `test_face_blink_threshold_in_range`; value 0.2, comment marked PROVISIONAL
  - AC9: existing 30 tests unchanged and passing; 6 head and 8 hand registry entries

## Results
Recorded as comments on the issue and the PR by `/test` (or `/uat-result`), so recording a result never changes the code that was tested.
