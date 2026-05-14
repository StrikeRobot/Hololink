"""
Synthetic vision service. Simulates ArUco marker detection and fingertip
pose estimation. Function signatures accept real frame bytes so a real
OpenCV/MediaPipe implementation can replace the internals without changing callers.
"""
import math
import time
import random
from dataclasses import dataclass, field


@dataclass
class DetectedMarker:
    marker_id: int
    corners: list[list[float]]
    center: list[float]
    confidence: float


@dataclass
class Fingertip:
    finger: str
    position: list[float]
    confidence: float


@dataclass
class VisionResult:
    markers: list[DetectedMarker] = field(default_factory=list)
    fingertips: list[Fingertip] = field(default_factory=list)
    tracking_quality: str = "good"
    processed_at: float = field(default_factory=time.time)


_FINGER_NAMES = ["thumb", "index", "middle", "ring", "pinky"]


def detect(frame_bytes: bytes | None, ts: float, active_marker_ids: list[int]) -> VisionResult:
    """
    Process a camera frame and return detected markers + fingertip poses.
    In synthetic mode, generates plausible animated values driven by ts.
    """
    markers: list[DetectedMarker] = []
    for mid in active_marker_ids[:4]:
        phase = ts * 0.3 + mid * 1.1
        cx = 320 + 120 * math.sin(phase)
        cy = 240 + 80 * math.cos(phase * 0.7)
        half = 25.0
        corners = [
            [cx - half, cy - half],
            [cx + half, cy - half],
            [cx + half, cy + half],
            [cx - half, cy + half],
        ]
        markers.append(DetectedMarker(
            marker_id=mid,
            corners=corners,
            center=[cx, cy],
            confidence=0.85 + 0.1 * math.sin(ts + mid),
        ))

    fingertips: list[Fingertip] = []
    base_x = 300 + 60 * math.sin(ts * 0.5)
    base_y = 200 + 40 * math.cos(ts * 0.4)
    base_z = 0.45 + 0.1 * math.sin(ts * 0.3)
    for i, name in enumerate(_FINGER_NAMES):
        spread = 18 * (i - 2)
        curl = 0.1 * math.sin(ts * 0.8 + i)
        fingertips.append(Fingertip(
            finger=name,
            position=[base_x + spread, base_y - 30 * (1 - curl), base_z + curl * 0.05],
            confidence=0.9 + 0.05 * math.cos(ts + i),
        ))

    quality = "good" if len(markers) >= 2 else ("poor" if markers else "lost")
    return VisionResult(markers=markers, fingertips=fingertips, tracking_quality=quality)


def estimate_pinch(result: VisionResult) -> tuple[float, list[float]]:
    """
    Return (pinch_strength 0-1, pinch_position [x,y,z]) from fingertip data.
    Pinch = distance between thumb and index fingertip, normalised.
    """
    tips = {f.finger: f for f in result.fingertips}
    if "thumb" not in tips or "index" not in tips:
        return 0.0, [0.0, 0.0, 0.0]
    t = tips["thumb"].position
    i = tips["index"].position
    dist = math.sqrt(sum((a - b) ** 2 for a, b in zip(t, i)))
    strength = max(0.0, min(1.0, 1.0 - dist / 60.0))
    mid = [(a + b) / 2 for a, b in zip(t, i)]
    return strength, mid
