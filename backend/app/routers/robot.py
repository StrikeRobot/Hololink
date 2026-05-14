import math
from fastapi import APIRouter
from app.schemas import RobotConfig, JointState
from app.services.arm_state import arm
from app.services.kinematics import DH_PARAMS, JOINT_LIMITS, forward_kinematics
from app.services.telemetry import buffer

router = APIRouter(prefix="/robot", tags=["robot"])

LINK_LENGTHS = [abs(d[1]) if abs(d[1]) > abs(d[0]) else abs(d[0]) for d in DH_PARAMS]


@router.get("/config", response_model=RobotConfig)
def get_robot_config():
    return RobotConfig(
        dof=6,
        link_lengths=LINK_LENGTHS,
        joint_limits=list(JOINT_LIMITS),
    )


@router.get("/state", response_model=JointState)
def get_robot_state():
    return JointState(
        angles=arm.angles,
        gripper=arm.gripper,
        latency_ms=0.0,
        ts=0.0,
    )


@router.get("/telemetry")
def get_telemetry(n: int = 60):
    points = buffer.recent(n)
    return [
        {
            "ts": p.ts,
            "angles": p.angles,
            "gripper": p.gripper,
            "latency_ms": p.latency_ms,
        }
        for p in points
    ]


@router.get("/end-effector")
def get_end_effector():
    T = forward_kinematics(arm.angles)
    return {
        "position": T[:3, 3].tolist(),
        "rotation_matrix": T[:3, :3].tolist(),
    }
