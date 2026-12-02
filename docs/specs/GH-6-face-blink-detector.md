# Spec: #6 Detect a blink as a liveness signal (face_blink)

- **Issue:** #6 · **Assessment:** [docs/assessments/GH-6-face-blink-detector.md](../assessments/GH-6-face-blink-detector.md) (Option A approved at G1, priority High) · **ADRs:** none
- **Status:** Draft · **Approved by:** — on —
- **Protected areas:** ⚠️ **detection logic and thresholds in `CHL_primitives.py`** (AGENTS.md §4) → `human-review`. Human code review at G3. Not eligible for the no-UAT lane.

## 1. Goal
Add the first Group 2 (face) detector, `face_blink`. It tells the challenge whether a person's eyes are closed on one frame, so the face-verification app can ask for a blink as a liveness step that a printed photo can't do. It follows the same per-frame style, NaN rule and registry pattern as the head and hand detectors. A new `FACE_DETECTORS` registry holds it and future face detectors.

## 2. User stories
- As the face-verification app, I want `face_blink(left_eye, right_eye)` to tell me whether both eyes are closed on a frame, so that I can find a blink (open → closed → open) across a challenge recording.
- As a person doing the challenge, I want my real blink detected, and not a squint, a wink or a frame where my eyes weren't measured, so that I pass when I really blink and nobody passes by accident.

## 3. Acceptance criteria
Openness values are on a 0.0 (fully closed) to 1.0 (fully open) scale. `T` is the new constant `FACE_BLINK_OPENNESS`. Its value is still to be decided (see §9, Q1). Tests use values relative to `T`, so they don't depend on the number.

**AC1: Both eyes closed fires**
- Given left-eye openness `< T` and right-eye openness `< T` (e.g. both 0.0, or both `T - 0.05`)
- When `face_blink(left_eye, right_eye)` is called
- Then it returns `True`

**AC2: Open eyes don't fire**
- Given both openness values `>= T` (e.g. both 1.0, or both `T + 0.05`)
- When `face_blink` is called
- Then it returns `False`

**AC3: Exactly at the threshold doesn't fire** (strict comparison, no false positive at the edge)
- Given one or both values exactly equal to `T`, and the other below `T`
- When `face_blink` is called
- Then it returns `False`

**AC4: One eye closed (a wink) doesn't fire**
- Given one eye `< T` and the other `>= T`, in either order
- When `face_blink` is called
- Then it returns `False`

**AC5: NaN never fires**
- Given either value or both are `NaN` (openness not measured), including when the other eye is closed
- When `face_blink` is called
- Then it returns `False`, with no exception

**AC6: Out-of-range values are treated as plain numbers**
- Given values outside 0.0–1.0 that some trackers produce (e.g. `-0.1` or `1.2`)
- When `face_blink` is called
- Then they are compared to `T` as they are, with no clamping and no exception: both `-0.1` → `True`, both `1.2` → `False`

**AC7: The face registry**
- Given the module is imported
- When `FACE_DETECTORS` is read
- Then it is a dict whose keys are exactly `{"face_blink"}`, mapping to the callable `face_blink`

**AC8: The threshold is a named constant**
- Given the module is imported
- Then `FACE_BLINK_OPENNESS` is a float strictly between 0.0 and 1.0, defined in the THRESHOLDS section at the top with a comment saying what it means and where its value came from

**AC9: Existing detectors are unchanged**
- Given the existing head and hand tests
- When `make check` runs
- Then they all pass unchanged, and `HEAD_DETECTORS` and `HAND_DETECTORS` keep exactly their current keys

## 4. Out of scope
- Checking a blink across frames (open → closed → open), timing, frame rates or blink duration: this belongs to the challenge stage in the face-verification app (see §9, Q2).
- Converting a tracker's own score (e.g. a blink score where 1.0 = closed) to openness: the calling app does this before calling.
- Any head-pose guard, e.g. ignoring blinks while looking down (assessment Option B), and any stateful detector (Option C).
- `face_wink` or any other face detector.
- Changing any existing threshold, detector, sign convention or registry.
- A combined registry of all detectors.
- Renaming `_valid` or changing its behaviour. It is reused as it is; only its docstring may be widened from "angle" to "value" if the builder needs that for clarity.

## 5. Design notes
- **Files / modules likely touched:**
  - `CHL_primitives.py`:
    - `FACE_BLINK_OPENNESS` in the THRESHOLDS section, with a comment. Value from §9 Q1.
    - A new `FACE DETECTORS (Group 2)` section between the head registry and the hand detectors, with `face_blink(left_eye, right_eye) -> bool`. It checks `_valid(left_eye, right_eye)` first (NaN → `False`), then returns `left_eye < FACE_BLINK_OPENNESS and right_eye < FACE_BLINK_OPENNESS`.
    - The docstring states the 0.0 = closed / 1.0 = open scale, that one frame means "eyes closed", and that the challenge stage must check open → closed → open.
    - A `FACE REGISTRY` section with `FACE_DETECTORS = {"face_blink": face_blink}`.
    - Comment-only updates: the module header's group list (Group 1 head and Group 3 hand done, Group 2 face started) and the "REGISTRY (head only for now)" banner text.
  - `test_CHL_primitives.py`: import `face_blink`, `FACE_DETECTORS` and `FACE_BLINK_OPENNESS`, and add a `FACE: blink` section and a `FACE registry` section.
  - `docs/product/ARCHITECTURE.md`:
    - The modules table: the face detectors row is no longer "planned", and `FACE_BLINK_OPENNESS` goes in the thresholds row.
    - Data model: face inputs `left_eye`, `right_eye` openness 0.0–1.0, NaN when not measured.
    - Gotchas: a per-frame blink means "eyes closed"; the challenge stage checks open → closed → open.
- **Data model / migrations:** none.
- **Config / env vars:** none.
- **External APIs:** none. Openness comes from the upstream tracker in the calling app.
- **UI notes / copy:** none. This is a library.
- **Error states and edge cases:** NaN → `False` (AC5). Exactly at threshold → `False` (AC3). Out of range → compared as is (AC6). Values are assumed to be floats; non-numeric input is not handled, the same as the existing detectors.

## 6. Test plan
| AC | Unit test(s) in `test_CHL_primitives.py` | Notes |
|---|---|---|
| AC1 | `test_face_blink_fires_when_both_eyes_closed` | 0.0/0.0 and `T-0.05`/`T-0.05` |
| AC2 | `test_face_blink_false_when_eyes_open` | 1.0/1.0 and `T+0.05`/`T+0.05` |
| AC3 | `test_face_blink_false_at_threshold` | `T`/`T`, `T`/0.0, 0.0/`T` |
| AC4 | `test_face_blink_false_on_wink` | closed/open and open/closed |
| AC5 | `test_face_blink_false_on_nan` | NaN/closed, closed/NaN, NaN/NaN |
| AC6 | `test_face_blink_out_of_range_values` | -0.1/-0.1 → True, 1.2/1.2 → False |
| AC7 | `test_face_registry_has_blink` | same shape as the head and hand registry tests |
| AC8 | `test_face_blink_threshold_in_range` | `0.0 < T < 1.0` |
| AC9 | existing suite, unchanged | `make check` |

**UAT outline:** in a Python shell on the branch (`python -c …` or `python -m pytest -v -k face`):
1. Run `make check`: all green.
2. Call `face_blink` with both eyes closed (0.05, 0.05) → `True`; both open (0.9, 0.9) → `False`; a wink (0.05, 0.9) → `False`; `NaN` for one eye → `False`.
3. If you have them, feed a few real openness readings from your tracker (open, blink, squint, looking down) and check the result matches what you did. Record only summary numbers, no face data.
4. Check that `FACE_DETECTORS["face_blink"]` is the detector.

## 7. Rollout and rollback
- **Feature flag:** none. The detector does nothing until the face-verification app asks for `face_blink` in a challenge, so the app decides when it goes live.
- **Rollout:** the calling app takes the new `CHL_primitives.py` (manual deploy) and starts using `face_blink` only once it checks open → closed → open across frames.
- **Rollback:** revert the PR. No data to clean up. The app must stop asking for `face_blink` first.

## 8. Slices (if split)
Not split. About 40 lines of code, 70 of tests and 10 of docs: well under 1 day / 400 lines.

## 9. Open questions
1. **Threshold value (blocks approval).** `PRODUCT.md` says thresholds need evidence from real readings. What value should `FACE_BLINK_OPENNESS` have, and from which readings (summary numbers only, e.g. "open 0.7–0.95, blink 0.0–0.12, squint 0.3–0.4 across N people")? If no readings exist yet, do you accept a provisional value (e.g. 0.2) marked as provisional in the comment, on the condition that the app doesn't use `face_blink` in a live challenge until it's confirmed?
2. **Challenge stage.** Does the face-verification app already require open → closed → open for a blink? If not, it needs its own issue in that app before `face_blink` is used live (a closed-eyes photo would otherwise pass).
3. **Upstream scale.** Does your tracker give openness (1.0 = open) or a blink score (1.0 = closed)? The spec assumes the app converts to openness before calling. This affects UAT step 3, not the code.
