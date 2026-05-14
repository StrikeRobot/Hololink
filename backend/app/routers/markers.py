from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.db import get_session
from app.models import Marker
from app.schemas import MarkerCreate, MarkerRead, MarkerUpdate

router = APIRouter(prefix="/markers", tags=["markers"])


@router.get("/", response_model=list[MarkerRead])
def list_markers(active_only: bool = False, db: Session = Depends(get_session)):
    stmt = select(Marker)
    if active_only:
        stmt = stmt.where(Marker.active == True)
    return db.exec(stmt.order_by(Marker.marker_id)).all()


@router.post("/", response_model=MarkerRead, status_code=201)
def create_marker(body: MarkerCreate, db: Session = Depends(get_session)):
    existing = db.exec(select(Marker).where(Marker.marker_id == body.marker_id)).first()
    if existing:
        raise HTTPException(409, f"Marker ID {body.marker_id} already registered")
    marker = Marker(**body.model_dump())
    db.add(marker)
    db.commit()
    db.refresh(marker)
    return marker


@router.get("/{marker_id}", response_model=MarkerRead)
def get_marker(marker_id: int, db: Session = Depends(get_session)):
    m = db.exec(select(Marker).where(Marker.marker_id == marker_id)).first()
    if not m:
        raise HTTPException(404, "Marker not found")
    return m


@router.patch("/{marker_id}", response_model=MarkerRead)
def update_marker(marker_id: int, body: MarkerUpdate, db: Session = Depends(get_session)):
    m = db.exec(select(Marker).where(Marker.marker_id == marker_id)).first()
    if not m:
        raise HTTPException(404, "Marker not found")
    for k, v in body.model_dump(exclude_none=True).items():
        setattr(m, k, v)
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


@router.delete("/{marker_id}", status_code=204)
def delete_marker(marker_id: int, db: Session = Depends(get_session)):
    m = db.exec(select(Marker).where(Marker.marker_id == marker_id)).first()
    if not m:
        raise HTTPException(404, "Marker not found")
    db.delete(m)
    db.commit()
