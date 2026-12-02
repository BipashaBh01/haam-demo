# Architecture map

> Agents read this at the start of every session (imported by `AGENTS.md`). It is a **map**, not full documentation: enough for a new agent to find its way in two minutes.
> Agents keep it current: if your PR changes structure or you discover a gotcha, update this file in the same PR.

## Stack
- Language / framework: Python 3.11, standard library only (`math`). No framework.
- Database: none.
- Hosting / deploy target: none. This is a library imported by a larger app; deploys are manual (`"deploy": "manual"`).
- Key external services: none. Head angles and finger states come from an upstream face/hand tracker in the calling app; this code never calls it.

## Repository layout
```
CHL_primitives.py        per-frame action detectors (the product code)
test_CHL_primitives.py   pytest tests for every detector
requirements-dev.txt     pinned dev/CI tools: pytest, ruff, pip-audit
pyproject.toml           ruff and pytest settings (keeps them out of kit folders and worktrees)
.python-version          Python version CI uses
Makefile                 the command contract (make setup / check / audit …)
docs/                    HAAM process, product and architecture docs
tools/haam/, scripts/    HAAM kit tooling (not product code)
.agents/, .claude/, .github/  agent skills, agent config, CI workflows
```

## Main modules
| Module / path | Responsibility | Protected area? |
|---|---|---|
| `CHL_primitives.py`: thresholds | `HEAD_TURN_DEGREES` (20°), `HEAD_TILT_DEGREES` (18°), `HEAD_PITCH_DEGREES` (15°): how far a head must move to count. `FACE_BLINK_OPENNESS` (0.2, **provisional**: not yet based on real readings; confirm before live use): eye openness below which an eye counts as closed | proposed (see AGENTS.md §4) |
| `CHL_primitives.py`: head detectors (Group 1) | `head_turn_left/right`, `head_tilt_left/right`, `head_look_up/down(yaw, pitch, roll) -> bool` | proposed |
| `CHL_primitives.py`: hand detectors (Group 3) | `hand_one_finger`, `hand_peace`, `hand_three`, `hand_four`, `hand_five`, `hand_fist`, `hand_thumbs_up`, `hand_rock(fingers, thumb_up, palm_faces) -> bool` | proposed |
| `CHL_primitives.py`: face detectors (Group 2) | `face_blink(left_eye, right_eye) -> bool`. More face detectors planned | proposed |
| `CHL_primitives.py`: registries | `HEAD_DETECTORS`, `FACE_DETECTORS`, `HAND_DETECTORS`: map each primitive key (e.g. `"head_turn_left"`) to its detector | proposed |

## Data model (key entities)
No stored data. Each detector answers "is this action happening on this one frame?":
- **Head inputs:** `yaw`, `pitch`, `roll` in degrees, on the real (unmirrored) angles. Any may be `NaN` when no face/pose was found; a detector given a NaN it needs returns `False`.
- **Face inputs:** `left_eye`, `right_eye` are eye openness from 0.0 (fully closed) to 1.0 (fully open); the calling app converts its tracker's score to this scale. Either may be `NaN` when not measured, which returns `False`.
- **Hand inputs:** `fingers` is a list of 5 booleans, `[thumb, index, middle, ring, pinky]`, `True` = extended; `thumb_up` is a bool; `palm_faces` is True when the palm faces the camera flat.
- A later stage (outside this repo) runs the detectors across a whole challenge recording to work out the order the actions happened in.

## Environments
| Env | URL | How it's deployed |
|---|---|---|
| Local | none (library) | `make test`; `make dev` only prints a hint |
| Production | none | manual: the calling app takes a new version of `CHL_primitives.py` |

## Configuration
- No env vars or secrets. Tuning lives in the threshold constants at the top of `CHL_primitives.py`.

## Testing
- Unit tests live in `test_CHL_primitives.py`, run with `make test` (pytest).
- Synthetic test fixtures: inline angle values and finger lists in the tests; no recordings or real face data.
- E2E / browser: none.

## Gotchas
- **Angle sign conventions:** a left head turn is **positive** yaw, looking down is **positive** pitch, a left tilt is **negative** roll. These were confirmed against real readings. Don't "fix" a sign without new real data.
- **Dominant movement:** every head detector also requires its angle to be the largest relevant one, so a tilt doesn't read as a turn. Keep that when adding detectors.
- **Mirroring** is handled at display time in the calling app, never here.
- **Palm rule:** hand gestures need `palm_faces=True`, except `hand_thumbs_up`, which is naturally shown with the palm sideways.
- **Blink is per frame:** `face_blink` True means "both eyes closed on this frame", not a whole blink. A closed-eyes photo fires on every frame, so the challenge stage (outside this repo) must require open → closed → open.
- `hand_three` accepts two finger patterns (index+middle+ring, or thumb+index+middle).
- Changing a threshold changes what users must do to pass a challenge: say so in the PR.
