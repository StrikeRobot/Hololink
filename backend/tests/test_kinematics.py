import math
import numpy as np
import pytest
from app.services.kinematics import forward_kinematics, inverse_kinematics, interpolate_joints


def test_fk_home_returns_4x4():
    T = forward_kinematics([0.0] * 6)
    assert T.shape == (4, 4)
    assert T[3, 3] == pytest.approx(1.0)


def test_fk_rotation_is_valid():
    T = forward_kinematics([0.1, -0.2, 0.3, -0.4, 0.5, -0.6])
    R = T[:3, :3]
    assert np.allclose(R @ R.T, np.eye(3), atol=1e-6)
    assert abs(np.linalg.det(R) - 1.0) < 1e-6


def test_ik_converges_on_fk_target():
    angles_in = [0.1, -0.5, 0.3, -0.8, 0.2, 0.0]
    T_target = forward_kinematics(angles_in)
    q_out, converged = inverse_kinematics(T_target, q_init=[0.0] * 6)
    assert converged
    T_check = forward_kinematics(q_out)
    assert np.allclose(T_check[:3, 3], T_target[:3, 3], atol=1e-2)


def test_ik_at_home_stays_near_home():
    T_home = forward_kinematics([0.0] * 6)
    q, converged = inverse_kinematics(T_home, q_init=[0.0] * 6)
    assert converged
    T_check = forward_kinematics(q)
    assert np.allclose(T_check[:3, 3], T_home[:3, 3], atol=1e-3)


def test_interpolate_joints_endpoints():
    start = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    end = [1.0, -1.0, 0.5, -0.5, 0.3, -0.3]
    waypoints = interpolate_joints(start, end, steps=10)
    assert len(waypoints) == 11
    assert waypoints[0] == pytest.approx(start)
    assert waypoints[-1] == pytest.approx(end)


def test_interpolate_joints_midpoint():
    start = [0.0] * 6
    end = [2.0] * 6
    waypoints = interpolate_joints(start, end, steps=2)
    assert waypoints[1] == pytest.approx([1.0] * 6)
