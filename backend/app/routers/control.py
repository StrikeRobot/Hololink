"""
WebSocket endpoint /ws/control — bidirectional pose / telemetry stream.
Client → server:  { type: "frame", ts, markers, fingertips }
                  { type: "cmd",   name }
                  { type: "ping" }
Server → client:  { type: "joint", angles, gripper, latency_ms, ts }
                  { type: "status", tracking, marker_count }
                  { type: "error",  message }
                  { type: "pong" }
"""
import asyncio
import json
import time
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlmodel import Session, select
from app.db import engine
from app.models import ARSession, Command, JointSnapshot
from app.services.arm_state import arm
from app.services.vision import detect, estimate_pinch, VisionResult
from app.services.command_mapper import map_vision_to_command
from app.services.kinematics import inverse_kinematics
from app.services.telemetry import buffer

router = APIRouter(tags=["control"])

TICK_HZ = 30
TICK_INTERVAL = 1.0 / TICK_HZ


@router.websocket("/ws/control")
async def control(ws: WebSocket):
    await ws.accept()
    session_id: int | None = None

    with Session(engine) as db:
        active_markers = {
            m.marker_id: m.action
            for m in db.exec(select(__import__("app.models", fromlist=["Marker"]).Marker)
                             .where(__import__("app.models", fromlist=["Marker"]).Marker.active == True)).all()
        }

    async def ticker():
        while True:
            t0 = time.perf_counter()
            arm.tick()
            latency = (time.perf_counter() - t0) * 1000
            buffer.push(arm.angles, arm.gripper, latency)
            await ws.send_text(json.dumps({
                "type": "joint",
                "angles": arm.angles,
                "gripper": arm.gripper,
                "latency_ms": round(latency, 2),
                "ts": time.time(),
            }))
            await asyncio.sleep(TICK_INTERVAL)

    ticker_task = asyncio.create_task(ticker())

    try:
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            t_recv = time.perf_counter()
            event_type = msg.get("type")

            if event_type == "ping":
                await ws.send_text(json.dumps({"type": "pong"}))

            elif event_type == "frame":
                ts = float(msg.get("ts", time.time()))
                vision = detect(None, ts, list(active_markers.keys()))
                cmd = map_vision_to_command(vision, active_markers)
                if cmd:
                    arm.apply_command(cmd)
                    _record_command(session_id, cmd, "gesture")
                await ws.send_text(json.dumps({
                    "type": "status",
                    "tracking": vision.tracking_quality,
                    "marker_count": len(vision.markers),
                    "gesture_cmd": cmd,
                }))

            elif event_type == "cmd":
                name = msg.get("name", "")
                try:
                    arm.apply_command(name)
                    _record_command(session_id, name, "manual")
                except Exception as exc:
                    await ws.send_text(json.dumps({"type": "error", "message": str(exc)}))

            elif event_type == "set_session":
                session_id = int(msg.get("session_id", 0)) or None

    except WebSocketDisconnect:
        pass
    finally:
        ticker_task.cancel()


def _record_command(session_id: int | None, name: str, source: str) -> None:
    with Session(engine) as db:
        import json as _json
        cmd = Command(session_id=session_id, name=name, source=source,
                      angles_json=_json.dumps(arm.angles))
        db.add(cmd)
        db.commit()
