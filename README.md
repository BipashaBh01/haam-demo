# CHL Primitives — HAAM Methodology Demonstration

This repository is a demonstration of applying the **HAAM (Human-Agent Agile Methodology)** to a real project, using **Claude Code** as the AI agent. It was built as a coursework exercise to show the methodology's lifecycle and, in particular, **the role of the human in a semi-automated workflow**.

---

## What this project is

The code is a small slice of a **face anti-spoofing / liveness-verification** project. The core file, `CHL_primitives.py`, contains per-frame "detectors" that read a user's head, hand and face movements to confirm a real, live person is present (rather than a photo or video). Its test file, `test_CHL_primitives.py`, automatically verifies those detectors behave correctly.

HAAM was applied to these two files to demonstrate the full idea-to-ship cycle on a small but high-value part of a project.

---

## What was built through HAAM

A single feature was taken end-to-end through the HAAM lifecycle:

> **`face_blink`** — a detector that reports when a user blinks (both eyes closed on a frame). A blink is a strong anti-spoofing signal, because a printed photo cannot blink.

This change is now merged into `main`. It travelled through every stage of the methodology, with a human making each key decision.

---

## The lifecycle, and where the human decided

HAAM moves a change from idea to release through five checkpoints ("gates"). The agent does the work between the gates; a human owns the gates themselves. These gates are **enforced automatically** — no one, including me, can add changes directly; every change must pass formal review, and the AI agent cannot approve or release its own work.

| Gate | Who decides | What happened here |
|------|-------------|--------------------|
| **1 – Approve the idea** | Human | I approved the blink feature at High priority. The agent suggested it but could not approve its own suggestion. |
| **2 – Approve the plan** | Human | I reviewed and approved the detailed specification, and decided the threshold value (set provisional, to be confirmed with real data). |
| **3 – Automatic checks** | System | Automated error checks, a security scan and two independent AI code reviews ran — all passed. |
| **4 – Test it myself** | Human | I tested `face_blink` by hand and confirmed every case before approving. |
| **5 – Release it** | Human | I gave the final go-ahead to merge and close the feature. |

---

## Where to look (for a reviewer)

| What | Where |
|------|-------|
| The feature code | `CHL_primitives.py` — see the `face_blink` function and the `FACE_DETECTORS` registry |
| The tests | `test_CHL_primitives.py` — one test per acceptance criterion |
| The assessment (value/risk/options) | `docs/assessments/GH-6-face-blink-detector.md` |
| The approved specification | `docs/specs/GH-6-face-blink-detector.md` |
| The full decision trail | **Issue #6** — shows every gate approved in my name |
| The merged change + checks | **Pull request #7** |
| The methodology configuration | `AGENTS.md`, `haam.config.json`, `.github/workflows/` |

---

## Running the tests

With Python 3.11 and the dev tools installed (`make setup`), run:

```
make check
```

This runs the full test suite. All tests pass, including the new `face_blink` tests.

---

## A note on what is deliberately left open

The blink threshold (`FACE_BLINK_OPENNESS`) is intentionally set to a **provisional** value, because no real eye-tracking data was available for this exercise. It is clearly marked as provisional in the code and would be confirmed with real readings before any live use. This is a normal, documented state in an ongoing project — not unfinished work.

---

*Built with the HAAM kit and Claude Code. Humans decide; agents execute; everything is recorded in Git.*
