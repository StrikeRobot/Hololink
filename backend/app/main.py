from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.db import init_db
from app.services.seed import seed
from app.routers import sessions, markers, robot, calibration, control


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed()
    yield


app = FastAPI(
    title="Hololink API",
    description="AR-gesture control surface for a 6-DOF robotic arm",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sessions.router)
app.include_router(markers.router)
app.include_router(robot.router)
app.include_router(calibration.router)
app.include_router(control.router)


@app.get("/health")
def health():
    return {"status": "ok"}
