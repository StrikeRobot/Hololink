from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field
import json


class ARSession(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    started_at: datetime = Field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None
    frame_count: int = 0
    command_count: int = 0


class Marker(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    marker_id: int = Field(index=True, unique=True)
    label: str
    action: str
    size_mm: float = 50.0
    active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Command(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: Optional[int] = Field(default=None, foreign_key="arsession.id")
    name: str
    source: str = "manual"
    issued_at: datetime = Field(default_factory=datetime.utcnow)
    angles_json: Optional[str] = None

    @property
    def angles(self) -> list[float]:
        return json.loads(self.angles_json) if self.angles_json else []


class JointSnapshot(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: Optional[int] = Field(default=None, foreign_key="arsession.id")
    captured_at: datetime = Field(default_factory=datetime.utcnow)
    angles_json: str = "[]"
    gripper: float = 0.0
    latency_ms: float = 0.0
