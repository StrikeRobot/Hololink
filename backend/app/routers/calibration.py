"""
Camera-to-world calibration. Stores a 4×4 homogeneous transform
that maps camera pixel coords to robot world coords.
"""
from datetime import datetime
from fastapi import APIRouter
from app.schemas import CalibrationSet, CalibrationRead

router = APIRouter(prefix="/calibration", tags=["calibration"])

_identity = [[1.0, 0.0, 0.0, 0.0],
             [0.0, 1.0, 0.0, 0.0],
             [0.0, 0.0, 1.0, 0.0],
             [0.0, 0.0, 0.0, 1.0]]

_store: dict = {"matrix": _identity, "updated_at": None}


@router.get("/", response_model=CalibrationRead)
def get_calibration():
    return CalibrationRead(matrix=_store["matrix"], updated_at=_store["updated_at"])


@router.put("/", response_model=CalibrationRead)
def set_calibration(body: CalibrationSet):
    if len(body.matrix) != 4 or any(len(row) != 4 for row in body.matrix):
        from fastapi import HTTPException
        raise HTTPException(422, "Matrix must be 4×4")
    _store["matrix"] = body.matrix
    _store["updated_at"] = datetime.utcnow()
    return CalibrationRead(matrix=_store["matrix"], updated_at=_store["updated_at"])


@router.delete("/", status_code=204)
def reset_calibration():
    _store["matrix"] = _identity
    _store["updated_at"] = None
