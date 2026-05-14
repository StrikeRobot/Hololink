import pytest
from app.services.vision import VisionResult, Fingertip
from app.services.command_mapper import classify_gesture, gesture_to_command, map_vision_to_command


def _make_fingertips(thumb_pos, index_pos):
    return [
        Fingertip("thumb",  thumb_pos,  0.9),
        Fingertip("index",  index_pos,  0.9),
        Fingertip("middle", [300, 190, 0.5], 0.8),
        Fingertip("ring",   [315, 185, 0.5], 0.8),
        Fingertip("pinky",  [330, 180, 0.5], 0.8),
    ]


def test_pinch_grip_detected():
    tips = _make_fingertips([300, 200, 0.5], [302, 202, 0.5])
    result = VisionResult(fingertips=tips)
    assert classify_gesture(result) == "pinch_grip"


def test_open_hand_detected():
    tips = _make_fingertips([240, 200, 0.5], [340, 200, 0.5])
    result = VisionResult(fingertips=tips)
    g = classify_gesture(result)
    assert g in ("open_hand", "pinch_release")


def test_no_fingertips_returns_none():
    result = VisionResult(fingertips=[])
    assert classify_gesture(result) is None


def test_gesture_to_command_grip():
    assert gesture_to_command("pinch_grip") == "grip"


def test_gesture_to_command_release():
    assert gesture_to_command("pinch_release") == "release"


def test_marker_action_takes_precedence():
    assert gesture_to_command("pinch_grip", marker_action="home") == "home"


def test_map_vision_no_markers_no_fingers_returns_none():
    result = VisionResult()
    assert map_vision_to_command(result, {}) is None
