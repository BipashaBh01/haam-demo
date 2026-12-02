# Assessment: #6 Detect a blink as a liveness signal (face_blink)

- **Issue:** #6
- **Author:** Claude Code (Claude Opus 5.5) · **Date:** 2026-12-02
- **Recommendation:** Approve (Option A) · **Suggested priority:** High
- **Size:** XS

## 1. Problem and users
The challenge can't ask the person to blink yet. The idea adds a `face_blink` detector to `CHL_primitives.py`. It takes the left-eye and right-eye openness for one frame (0.0 = fully closed, 1.0 = fully open). It returns True when both eyes are below a blink threshold, and False when either value is NaN. End users would get a natural, easy challenge step. The face-verification app would get a liveness signal that a printed photo can't produce. This is the first Group 2 (face) detector.

## 2. Value
- It is directly on the current top priority in `PRODUCT.md`: "Group 2: face detectors".
- A blink is a well-known liveness cue. It is quick for the person and hard for a static photo to fake.
- It sets the pattern (a face registry and the input shape) that later face detectors will follow.
- Evidence: it was asked for by the product owner. There is no user or usage data yet.

## 3. Options
| Option | Description | Size | Pros | Cons |
|---|---|---|---|---|
| A | Per-frame `face_blink(left_eye, right_eye)`: both eyes `<` a new `FACE_BLINK_OPENNESS` constant, NaN → False. A new `FACE_DETECTORS` registry. The challenge stage (outside this repo) decides that a blink is open → closed → open across frames. | XS | Same shape as every other detector. Tiny and easy to test. Keeps sequence logic where it already lives. | On a single frame it really detects "eyes closed". A photo of someone with closed eyes fires on every frame unless the challenge stage checks for the open → closed → open change. |
| B | Option A plus a head-pose guard: also take `pitch`, and don't fire when the head is tipped well down. Looking down makes the eyelids look closed to many trackers. | S | Fewer false blinks while the person does `head_look_down`. | A different signature from the other face detectors. It mixes head and face inputs, and the pitch limit is a second threshold needing evidence. The challenge stage can get the same result by not asking for a blink during a look-down. |
| C | A stateful blink detector in this repo that tracks openness over a short window and fires on open → closed → open. | M | It really detects a blink, and is robust to a closed-eyes photo. | It breaks the module's per-frame design ("is this action happening on this one frame?"). Frame-rate and timing rules come into this repo. It duplicates the challenge stage's job. |
| Do nothing | No blink primitive. | – | No new false-positive risk. | Group 2 stays empty, and the challenge loses a strong, simple liveness cue. |

## 4. Technical feasibility
- **Modules affected:** `CHL_primitives.py` (a new threshold constant, a FACE DETECTORS (Group 2) section, a `FACE_DETECTORS` registry, and the stale "Group 1 head (this step)" header). `test_CHL_primitives.py` (new tests). `docs/product/ARCHITECTURE.md` (modules table, data model: the face inputs).
- **Data / migrations:** none. These are pure functions with no stored data.
- **External services:** none. Openness values come from the upstream tracker in the calling app.
- **Protected areas touched (AGENTS.md §4):** yes. Detection logic and thresholds in `CHL_primitives.py` need the `human-review` label and a human code review at G3. The change can't take the no-UAT lane.
- **Unknowns:**
  1. **The threshold value.** `PRODUCT.md` says thresholds need evidence from real readings. No openness readings are available here, so the value is unknown. A starting point of about 0.2 is common for normalised openness, but it must be confirmed. Recording only summary numbers in the PR (no face data) satisfies the "no real face data" rule.
  2. **What "openness" means upstream.** Some trackers report the opposite: for example, a blink score where 1.0 = closed. The calling app must convert to the 0.0 = closed / 1.0 = open scale this interface assumes. This should be stated in the docstring.
  3. **Out-of-range values** (below 0 or above 1, which some trackers produce). The proposal is to treat them as plain numbers, with no clamping and no error: a value below the threshold counts as closed. The spec should confirm this.
  4. **Who checks open → closed → open.** The challenge stage outside this repo is assumed to do it. This is what stops a closed-eyes photo from passing.
- **Spike:** not needed. The code change is trivial. The open questions are about data and product, not code.

## 5. Risks
| Risk | Area | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| A photo or frozen frame with closed eyes fires `face_blink` on every frame | security (anti-spoofing) | Medium | High | The challenge stage requires open frames before and after the closed ones. Name this clearly in the docstring and spec. |
| Threshold set too high: squinting, narrow eyes or looking down count as a blink | security / operational | Medium | High (false positive) | Pick the value from real readings across several people. Keep the default strict (low). |
| Threshold set too low: real blinks are missed, so a live person fails the challenge | operational | Medium | Medium | Same real readings. Blinks are brief, so the challenge stage should accept a single closed frame. |
| The upstream score is inverted (closed = 1.0) | operational | Low–Medium | High | State the scale in the docstring and the ARCHITECTURE data model. Check it with real readings during UAT. |
| One eye NaN (e.g. occluded by hair or glasses glare) | operational | Medium | Low | Return False, the same rule as existing detectors. The person can blink again. |

## 6. Recommendation
**Approve Option A, priority High.** It is the smallest change, matches the per-frame design and registry pattern exactly, and opens Group 2. The closed-eyes-photo risk belongs to the challenge stage that already orders actions across frames. The spec should say that a blink counts only as open → closed → open there.

What would change my mind: if the challenge stage can't check the change from open to closed and back, Option C (stateful) is needed instead. If real readings show looking down regularly drops openness below any workable threshold, Option B becomes worth it.

## 7. Questions for the decision maker
1. **Threshold evidence:** can you record openness values from a few real blinks and from normal open-eye frames, including looking down and squinting? This gives the `FACE_BLINK_OPENNESS` value (summary numbers only, in the PR). If not, is a provisional value acceptable until then, behind no challenge use?
2. **Challenge stage:** does the face-verification app already require open → closed → open for a blink, or does that need its own issue in that app?
3. **Upstream scale:** does your tracker give openness (1.0 = open) or a blink score (1.0 = closed)?
4. **Wink:** confirm a one-eye close must **not** fire `face_blink` (a separate `face_wink` could come later).
