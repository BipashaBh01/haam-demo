# Product context

> Agents read this at the start of every session (it is imported by `AGENTS.md`). Keep it under ~100 lines and current. Humans own this file.

## What it is
CHL Primitives is the per-frame detection layer of a **liveness / anti-spoofing challenge**. The person is asked to perform head and hand gestures on camera to prove a live person is present, not a photo or a video replay. Given one video frame's head angles (yaw, pitch, roll) or hand state (which fingers are extended, thumb direction, palm facing the camera), each detector says whether one specific action is happening right now: turning, tilting or tipping the head, or showing a hand gesture (one finger, peace, three, four, five, fist, thumbs up, rock). The face-verification app runs these across a whole challenge recording to check the actions happened, in the order asked.

## Who uses it
- **End users:** people verifying their identity remotely, performing the challenge in front of their camera.
- **Internal users:** our face-verification app, which imports this module.

## Why it matters now
No fixed deadline. The work is building out the remaining primitive groups (face detectors next) so the challenge can use them.

## Core journeys
1. A live person performs a requested head action and it is detected on the right frames, and not when they're merely moving a little.
2. A live person shows a requested hand gesture and it is detected; a turned or edge-on hand is not counted (except thumbs up).
3. When no face or pose is found (NaN angles), no action is ever reported.

## Non-negotiables
- **No false positives.** A detector must never report an action the person didn't deliberately make: a false detection weakens the anti-spoofing check.
- **Thresholds and angle sign conventions change only with evidence from real readings,** stated in the PR.
- **No real face data in the repo:** no face images, recordings or personal data in code, tests, fixtures or docs. Synthetic values only.

## Current priorities
1. Group 2: face detectors.

## Glossary
| Term | Meaning |
|---|---|
| UAT | User acceptance testing: a human checks the change works as intended |
| Liveness / anti-spoofing | Proving a live person is in front of the camera, not a photo or video replay |
| Primitive | One detectable action, e.g. `head_turn_left` or `hand_peace` |
| Challenge | A sequence of primitives a person is asked to perform, checked over a recording |
| Yaw / pitch / roll | Head turn / tip up-down / sideways tilt, in degrees, unmirrored |
| Palm faces | The palm is flat towards the camera, so the finger states can be trusted |
