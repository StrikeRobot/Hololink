"""
Maps vision gestures and marker detections to named arm commands.
Gestures are derived from the VisionResult by rule-based analysis.
"""
from app.services.vision import VisionResult, estimate_pinch


PINCH_GRIP_THRESHOLD = 0.75
PINCH_RELEASE_THRESHOLD = 0.25
SPREAD_THRESHOLD = 80.0


def _finger_spread(result: VisionResult) -> float:
    """Approximate hand spread from thumb to pinky distance."""
    tips = {f.finger: f.position for f in result.fingertips}
    if "thumb" not in tips or "pinky" not in tips:
        return 0.0
    t, p = tips["thumb"], tips["pinky"]
    return ((t[0] - p[0]) ** 2 + (t[1] - p[1]) ** 2) ** 0.5


def classify_gesture(result: VisionResult) -> str | None:
    """
    Return a gesture label or None if no clear gesture is detected.
    Labels: "pinch_grip", "pinch_release", "open_hand", "point"
    """
    if not result.fingertips:
        return None

    pinch_str, _ = estimate_pinch(result)
    spread = _finger_spread(result)

    if pinch_str >= PINCH_GRIP_THRESHOLD:
        return "pinch_grip"
    if pinch_str <= PINCH_RELEASE_THRESHOLD and spread > SPREAD_THRESHOLD:
        return "open_hand"
    if pinch_str <= PINCH_RELEASE_THRESHOLD:
        return "pinch_release"
    return None


def gesture_to_command(gesture: str | None, marker_action: str | None = None) -> str | None:
    """
    Resolve the highest-priority command from gesture + marker action.
    Marker action (if any) takes precedence over gesture.
    """
    if marker_action:
        return marker_action

    mapping = {
        "pinch_grip": "grip",
        "pinch_release": "release",
        "open_hand": "wave",
    }
    return mapping.get(gesture, None) if gesture else None


def map_vision_to_command(result: VisionResult, active_markers: dict[int, str]) -> str | None:
    """
    Full pipeline: vision result + active marker map → command name or None.
    active_markers: {marker_id: action_name}
    """
    marker_action: str | None = None
    for marker in result.markers:
        if marker.marker_id in active_markers and marker.confidence > 0.7:
            marker_action = active_markers[marker.marker_id]
            break

    gesture = classify_gesture(result)
    return gesture_to_command(gesture, marker_action)
