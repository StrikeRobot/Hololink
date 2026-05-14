from typing import Literal

# WebSocket event types sent from client to server
ClientEventType = Literal["frame", "cmd", "calibrate", "ping"]

# WebSocket event types sent from server to client
ServerEventType = Literal["joint", "pose", "status", "error", "pong"]

# Predefined arm commands
ArmCommand = Literal["home", "grip", "release", "wave", "extend", "retract", "tuck"]

COMMAND_DESCRIPTIONS: dict[str, str] = {
    "home": "Return all joints to zero position",
    "grip": "Close gripper fully",
    "release": "Open gripper fully",
    "wave": "Perform a wave motion sequence",
    "extend": "Extend arm to maximum reach",
    "retract": "Retract arm to compact position",
    "tuck": "Tuck arm to side-safe position",
}

HOME_ANGLES = [0.0, -1.5707, 0.0, -1.5707, 0.0, 0.0]
EXTEND_ANGLES = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
RETRACT_ANGLES = [0.0, -2.0, 2.0, -1.5707, 0.0, 0.0]
TUCK_ANGLES = [0.0, -2.5, 2.3, -1.3, 0.0, 0.0]
