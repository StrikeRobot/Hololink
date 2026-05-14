from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class SessionCreate(BaseModel):
    name: str


class SessionRead(BaseModel):
    id: int
    name: str
    started_at: datetime
    ended_at: Optional[datetime]
    frame_count: int
    command_count: int

    class Config:
        from_attributes = True


class MarkerCreate(BaseModel):
    marker_id: int
    label: str
    action: str
    size_mm: float = 50.0


class MarkerRead(BaseModel):
    id: int
    marker_id: int
    label: str
    action: str
    size_mm: float
    active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MarkerUpdate(BaseModel):
    label: Optional[str] = None
    action: Optional[str] = None
    size_mm: Optional[float] = None
    active: Optional[bool] = None


class RobotConfig(BaseModel):
    dof: int
    link_lengths: list[float]
    joint_limits: list[tuple[float, float]]


class JointState(BaseModel):
    angles: list[float]
    gripper: float
    latency_ms: float
    ts: float


class CalibrationSet(BaseModel):
    matrix: list[list[float]]


class CalibrationRead(BaseModel):
    matrix: list[list[float]]
    updated_at: Optional[datetime]
