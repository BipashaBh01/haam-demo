# ============================================================================
#  test_CHL_primitives.py — tests for the per-frame action detectors
# ============================================================================
#  Each detector answers "is this action happening in this one frame?".
#  These tests check each head and hand detector says True when the action
#  is clearly present, and False otherwise (wrong direction, below the
#  threshold, unknown angles, or a non-matching finger pattern).
#
#  Run them with:   pytest test_CHL_primitives.py
# ============================================================================

import math
import pytest

from CHL_primitives import (
    HEAD_TURN_DEGREES,
    HEAD_TILT_DEGREES,
    HEAD_PITCH_DEGREES,
    _valid,
    head_turn_left,
    head_turn_right,
    head_tilt_left,
    head_tilt_right,
    head_look_down,
    head_look_up,
    HEAD_DETECTORS,
    hand_one_finger,
    hand_peace,
    hand_three,
    hand_four,
    hand_five,
    hand_fist,
    hand_thumbs_up,
    hand_rock,
    HAND_DETECTORS,
)


# ===========================================================================
#  _valid helper
# ===========================================================================

def test_valid_true_for_real_numbers():
    """All real numbers should be treated as valid."""
    assert _valid(0.0, 10.0, -5.0) is True


def test_valid_false_when_any_nan():
    """Any NaN means the pose was not measured, so not valid."""
    assert _valid(0.0, math.nan, 5.0) is False


# ===========================================================================
#  HEAD — turn left / right (yaw)
# ===========================================================================

def test_head_turn_left_fires_on_strong_positive_yaw():
    """A clear positive yaw past the threshold is a left turn."""
    assert head_turn_left(yaw=30.0, pitch=0.0, roll=0.0) is True


def test_head_turn_left_false_below_threshold():
    """A small yaw under the threshold is not a deliberate turn."""
    assert head_turn_left(yaw=10.0, pitch=0.0, roll=0.0) is False


def test_head_turn_left_false_on_negative_yaw():
    """A negative yaw is a right turn, not a left turn."""
    assert head_turn_left(yaw=-30.0, pitch=0.0, roll=0.0) is False


def test_head_turn_right_fires_on_strong_negative_yaw():
    """A clear negative yaw past the threshold is a right turn."""
    assert head_turn_right(yaw=-30.0, pitch=0.0, roll=0.0) is True


def test_head_turn_false_when_tilt_dominates():
    """If roll is bigger than yaw, a turn should not fire (it's a tilt)."""
    # yaw past threshold, but roll is larger -> not a dominant turn.
    assert head_turn_left(yaw=25.0, pitch=0.0, roll=30.0) is False


def test_head_turn_false_on_nan():
    """Unknown yaw (NaN) can never fire a turn."""
    assert head_turn_left(yaw=math.nan, pitch=0.0, roll=0.0) is False
    assert head_turn_right(yaw=math.nan, pitch=0.0, roll=0.0) is False


# ===========================================================================
#  HEAD — tilt left / right (roll)
# ===========================================================================

def test_head_tilt_left_fires_on_strong_negative_roll():
    """A clear negative roll past the threshold is a left tilt."""
    assert head_tilt_left(yaw=0.0, pitch=0.0, roll=-25.0) is True


def test_head_tilt_right_fires_on_strong_positive_roll():
    """A clear positive roll past the threshold is a right tilt."""
    assert head_tilt_right(yaw=0.0, pitch=0.0, roll=25.0) is True


def test_head_tilt_false_when_turn_dominates():
    """If yaw is bigger than roll, a tilt should not fire."""
    assert head_tilt_right(yaw=40.0, pitch=0.0, roll=20.0) is False


def test_head_tilt_false_on_nan():
    """Unknown angles can never fire a tilt."""
    assert head_tilt_left(yaw=math.nan, pitch=0.0, roll=-25.0) is False


# ===========================================================================
#  HEAD — look up / down (pitch)
# ===========================================================================

def test_head_look_down_fires_on_strong_positive_pitch():
    """A clear positive pitch past the threshold is looking down."""
    assert head_look_down(yaw=0.0, pitch=20.0, roll=0.0) is True


def test_head_look_up_fires_on_strong_negative_pitch():
    """A clear negative pitch past the threshold is looking up."""
    assert head_look_up(yaw=0.0, pitch=-20.0, roll=0.0) is True


def test_head_look_false_below_threshold():
    """A small pitch under the threshold is not a deliberate look."""
    assert head_look_down(yaw=0.0, pitch=10.0, roll=0.0) is False


def test_head_look_false_when_tilt_dominates():
    """If roll is bigger than pitch, a look should not fire."""
    assert head_look_down(yaw=0.0, pitch=16.0, roll=30.0) is False


# ===========================================================================
#  HEAD registry
# ===========================================================================

def test_head_registry_has_all_six():
    """The registry should map all six head actions to callables."""
    assert set(HEAD_DETECTORS) == {
        "head_turn_left", "head_turn_right",
        "head_tilt_left", "head_tilt_right",
        "head_look_down", "head_look_up",
    }
    for fn in HEAD_DETECTORS.values():
        assert callable(fn)


# ===========================================================================
#  HAND — finger-pattern gestures (need palm facing camera)
# ===========================================================================

def test_one_finger_true_for_index_only():
    """Index up, all else down, palm facing -> one finger."""
    assert hand_one_finger([False, True, False, False, False],
                           thumb_up=False, palm_faces=True) is True


def test_one_finger_false_when_palm_not_facing():
    """Without a camera-facing palm, finger counts aren't trusted."""
    assert hand_one_finger([False, True, False, False, False],
                           thumb_up=False, palm_faces=False) is False


def test_peace_true_for_index_and_middle():
    """Index and middle up, palm facing -> peace sign."""
    assert hand_peace([False, True, True, False, False],
                      thumb_up=False, palm_faces=True) is True


def test_three_accepts_both_patterns():
    """Three fingers can be index/middle/ring or thumb/index/middle."""
    assert hand_three([False, True, True, True, False],
                      thumb_up=False, palm_faces=True) is True
    assert hand_three([True, True, True, False, False],
                      thumb_up=False, palm_faces=True) is True


def test_four_true_for_four_fingers():
    """Four fingers up (thumb down), palm facing -> four."""
    assert hand_four([False, True, True, True, True],
                     thumb_up=False, palm_faces=True) is True


def test_five_true_for_all_up():
    """All five up, palm facing -> five."""
    assert hand_five([True, True, True, True, True],
                     thumb_up=False, palm_faces=True) is True


def test_fist_true_for_all_down():
    """No fingers up, palm facing -> fist."""
    assert hand_fist([False, False, False, False, False],
                     thumb_up=False, palm_faces=True) is True


def test_rock_true_for_index_and_pinky():
    """Index and pinky up, palm facing -> rock sign."""
    assert hand_rock([False, True, False, False, True],
                     thumb_up=False, palm_faces=True) is True


def test_finger_gesture_false_on_wrong_pattern():
    """A gesture should not fire on a pattern that isn't its own."""
    # A fist pattern should not read as 'five'.
    assert hand_five([False, False, False, False, False],
                     thumb_up=False, palm_faces=True) is False


# ===========================================================================
#  HAND — thumbs up (special: palm may be sideways)
# ===========================================================================

def test_thumbs_up_true_without_facing_palm():
    """Thumbs up works with a sideways palm: thumb up, others folded."""
    assert hand_thumbs_up([True, False, False, False, False],
                          thumb_up=True, palm_faces=False) is True


def test_thumbs_up_false_when_thumb_not_up():
    """If the thumb isn't pointing up, it's not a thumbs-up."""
    assert hand_thumbs_up([True, False, False, False, False],
                          thumb_up=False, palm_faces=False) is False


def test_thumbs_up_false_when_other_fingers_extended():
    """A thumb plus another finger up is not a clean thumbs-up."""
    assert hand_thumbs_up([True, True, False, False, False],
                          thumb_up=True, palm_faces=False) is False


# ===========================================================================
#  HAND registry
# ===========================================================================

def test_hand_registry_has_all_eight():
    """The registry should map all eight hand actions to callables."""
    assert set(HAND_DETECTORS) == {
        "hand_one_finger", "hand_peace", "hand_three", "hand_four",
        "hand_five", "hand_fist", "hand_thumbs_up", "hand_rock",
    }
    for fn in HAND_DETECTORS.values():
        assert callable(fn)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])