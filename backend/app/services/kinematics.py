"""
6-DOF arm kinematics using modified DH parameters (UR5-style geometry).
Forward kinematics via DH transform chain; IK via damped least-squares.
"""
import math
import numpy as np


# Modified DH parameters [a, d, alpha, theta_offset] for a UR5-like arm
DH_PARAMS = [
    (0.0,      0.1625,  math.pi / 2,  0.0),
    (-0.4250,  0.0,     0.0,          0.0),
    (-0.3922,  0.0,     0.0,          0.0),
    (0.0,      0.1333,  math.pi / 2,  0.0),
    (0.0,      0.0997, -math.pi / 2,  0.0),
    (0.0,      0.0996,  0.0,          0.0),
]

JOINT_LIMITS = [
    (-math.pi, math.pi),
    (-math.pi, math.pi),
    (-math.pi, math.pi),
    (-math.pi, math.pi),
    (-math.pi, math.pi),
    (-math.pi, math.pi),
]


def _dh_transform(a: float, d: float, alpha: float, theta: float) -> np.ndarray:
    ct, st = math.cos(theta), math.sin(theta)
    ca, sa = math.cos(alpha), math.sin(alpha)
    return np.array([
        [ct, -st * ca,  st * sa, a * ct],
        [st,  ct * ca, -ct * sa, a * st],
        [0.0, sa,       ca,      d     ],
        [0.0, 0.0,      0.0,     1.0   ],
    ])


def forward_kinematics(angles: list[float]) -> np.ndarray:
    """Return 4×4 end-effector transform for the given joint angles."""
    T = np.eye(4)
    for i, (a, d, alpha, offset) in enumerate(DH_PARAMS):
        T = T @ _dh_transform(a, d, alpha, angles[i] + offset)
    return T


def _jacobian(angles: list[float]) -> np.ndarray:
    """Numeric Jacobian (6×n) via central differences."""
    n = len(angles)
    eps = 1e-6
    J = np.zeros((6, n))
    T0 = forward_kinematics(angles)
    p0 = T0[:3, 3]
    for i in range(n):
        dq = [a for a in angles]
        dq[i] += eps
        T1 = forward_kinematics(dq)
        dp = (T1[:3, 3] - p0) / eps
        # orientation velocity via skew-symmetric part
        dR = (T1[:3, :3] - T0[:3, :3]) / eps
        R0 = T0[:3, :3]
        S = dR @ R0.T
        J[:3, i] = dp
        J[3, i] = S[2, 1]
        J[4, i] = S[0, 2]
        J[5, i] = S[1, 0]
    return J


def inverse_kinematics(
    target: np.ndarray,
    q_init: list[float] | None = None,
    max_iter: int = 150,
    damping: float = 0.05,
    tol: float = 1e-3,
) -> tuple[list[float], bool]:
    """
    Damped least-squares IK. Returns (joint_angles, converged).
    target: 4×4 homogeneous transform of desired end-effector pose.
    """
    q = np.array(q_init if q_init else [0.0] * 6)
    target_pos = target[:3, 3]
    target_rot = target[:3, :3]

    for _ in range(max_iter):
        T = forward_kinematics(q.tolist())
        pos_err = target_pos - T[:3, 3]
        R_err = target_rot @ T[:3, :3].T
        # axis-angle from rotation error
        angle = math.acos(max(-1.0, min(1.0, (np.trace(R_err) - 1.0) / 2.0)))
        if abs(angle) < 1e-9:
            rot_err = np.zeros(3)
        else:
            rot_err = angle / (2.0 * math.sin(angle)) * np.array([
                R_err[2, 1] - R_err[1, 2],
                R_err[0, 2] - R_err[2, 0],
                R_err[1, 0] - R_err[0, 1],
            ])

        err = np.concatenate([pos_err, rot_err])
        if np.linalg.norm(err) < tol:
            return q.tolist(), True

        J = _jacobian(q.tolist())
        JJT = J @ J.T
        dq = J.T @ np.linalg.solve(JJT + damping ** 2 * np.eye(6), err)
        q += dq
        q = np.clip(q, [lo for lo, _ in JOINT_LIMITS], [hi for _, hi in JOINT_LIMITS])

    return q.tolist(), False


def interpolate_joints(
    start: list[float], end: list[float], steps: int = 20
) -> list[list[float]]:
    """Linear interpolation between two joint configurations."""
    waypoints = []
    for i in range(steps + 1):
        t = i / steps
        waypoints.append([s + t * (e - s) for s, e in zip(start, end)])
    return waypoints
