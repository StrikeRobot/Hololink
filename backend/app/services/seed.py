"""Seed the database with default markers and initial robot pose on first run."""
from sqlmodel import Session, select
from app.db import engine
from app.models import Marker

_DEFAULT_MARKER_DATA = [
    dict(marker_id=0,  label="Home",    action="home",    size_mm=50.0),
    dict(marker_id=1,  label="Grip",    action="grip",    size_mm=50.0),
    dict(marker_id=2,  label="Release", action="release", size_mm=50.0),
    dict(marker_id=3,  label="Wave",    action="wave",    size_mm=50.0),
    dict(marker_id=4,  label="Extend",  action="extend",  size_mm=60.0),
    dict(marker_id=5,  label="Retract", action="retract", size_mm=60.0),
]


def seed() -> None:
    with Session(engine) as session:
        existing = session.exec(select(Marker)).all()
        existing_ids = {m.marker_id for m in existing}
        for data in _DEFAULT_MARKER_DATA:
            if data["marker_id"] not in existing_ids:
                session.add(Marker(**data))
        session.commit()
