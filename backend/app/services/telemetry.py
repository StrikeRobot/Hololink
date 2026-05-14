"""
Rolling telemetry buffer for joint state history.
Stores recent snapshots for live chart and session replay.
"""
from collections import deque
from dataclasses import dataclass, field
import time
from app.config import settings


@dataclass
class TelemetryPoint:
    ts: float
    angles: list[float]
    gripper: float
    latency_ms: float


class TelemetryBuffer:
    def __init__(self, maxlen: int | None = None) -> None:
        self._buf: deque[TelemetryPoint] = deque(
            maxlen=maxlen or settings.telemetry_buffer_size
        )

    def push(self, angles: list[float], gripper: float, latency_ms: float) -> None:
        self._buf.append(TelemetryPoint(
            ts=time.time(),
            angles=list(angles),
            gripper=gripper,
            latency_ms=latency_ms,
        ))

    def recent(self, n: int = 60) -> list[TelemetryPoint]:
        return list(self._buf)[-n:]

    def all(self) -> list[TelemetryPoint]:
        return list(self._buf)

    def clear(self) -> None:
        self._buf.clear()

    def __len__(self) -> int:
        return len(self._buf)


buffer = TelemetryBuffer()
