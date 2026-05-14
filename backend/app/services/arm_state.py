"""
Robot arm state machine. Manages current joint configuration, gripper position,
and a pending command queue. Thread-safe via simple in-process state.
"""
import asyncio
import math
from app.events import (
    HOME_ANGLES, EXTEND_ANGLES, RETRACT_ANGLES, TUCK_ANGLES,
    ArmCommand,
)
from app.services.kinematics import interpolate_joints


class ArmState:
    def __init__(self) -> None:
        self.angles: list[float] = list(HOME_ANGLES)
        self.gripper: float = 0.0
        self._target: list[float] | None = None
        self._waypoints: list[list[float]] = []
        self._waypoint_idx: int = 0

    def apply_command(self, name: str) -> None:
        presets: dict[str, list[float]] = {
            "home":    HOME_ANGLES,
            "extend":  EXTEND_ANGLES,
            "retract": RETRACT_ANGLES,
            "tuck":    TUCK_ANGLES,
            "wave":    None,
        }
        if name == "grip":
            self.gripper = 1.0
            return
        if name == "release":
            self.gripper = 0.0
            return
        if name == "wave":
            self._start_wave()
            return
        target = presets.get(name)
        if target:
            self._waypoints = interpolate_joints(self.angles, target, steps=25)
            self._waypoint_idx = 0

    def _start_wave(self) -> None:
        mid = list(self.angles)
        mid[4] = math.pi / 4
        down = list(mid)
        down[4] = -math.pi / 4
        w1 = interpolate_joints(self.angles, mid, steps=12)
        w2 = interpolate_joints(mid, down, steps=12)
        w3 = interpolate_joints(down, mid, steps=12)
        w4 = interpolate_joints(mid, self.angles, steps=12)
        self._waypoints = w1 + w2 + w3 + w4
        self._waypoint_idx = 0

    def set_target_angles(self, angles: list[float]) -> None:
        self._waypoints = interpolate_joints(self.angles, angles, steps=10)
        self._waypoint_idx = 0

    def tick(self) -> bool:
        """Advance one step along the waypoint sequence. Returns True if still moving."""
        if self._waypoints and self._waypoint_idx < len(self._waypoints):
            self.angles = self._waypoints[self._waypoint_idx]
            self._waypoint_idx += 1
            return True
        self._waypoints = []
        return False

    @property
    def is_moving(self) -> bool:
        return bool(self._waypoints) and self._waypoint_idx < len(self._waypoints)


# Module-level singleton shared by the WebSocket control loop
arm = ArmState()
