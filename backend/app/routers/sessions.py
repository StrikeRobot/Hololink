from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.db import get_session
from app.models import ARSession
from app.schemas import SessionCreate, SessionRead

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("/", response_model=list[SessionRead])
def list_sessions(db: Session = Depends(get_session)):
    return db.exec(select(ARSession).order_by(ARSession.started_at.desc())).all()


@router.post("/", response_model=SessionRead, status_code=201)
def create_session(body: SessionCreate, db: Session = Depends(get_session)):
    session = ARSession(name=body.name)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/{session_id}", response_model=SessionRead)
def get_session_by_id(session_id: int, db: Session = Depends(get_session)):
    s = db.get(ARSession, session_id)
    if not s:
        raise HTTPException(404, "Session not found")
    return s


@router.patch("/{session_id}/end", response_model=SessionRead)
def end_session(session_id: int, db: Session = Depends(get_session)):
    s = db.get(ARSession, session_id)
    if not s:
        raise HTTPException(404, "Session not found")
    if s.ended_at:
        raise HTTPException(409, "Session already ended")
    s.ended_at = datetime.utcnow()
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


@router.delete("/{session_id}", status_code=204)
def delete_session(session_id: int, db: Session = Depends(get_session)):
    s = db.get(ARSession, session_id)
    if not s:
        raise HTTPException(404, "Session not found")
    db.delete(s)
    db.commit()
