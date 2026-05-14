import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine, Session
from sqlmodel.pool import StaticPool
import app.db as app_db
import app.services.seed as app_seed
import app.routers.control as app_control


@pytest.fixture(name="client")
def client_fixture(monkeypatch):
    test_engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    # Patch engine in every module that imported it directly
    monkeypatch.setattr(app_db, "engine", test_engine)
    monkeypatch.setattr(app_seed, "engine", test_engine)
    monkeypatch.setattr(app_control, "engine", test_engine)
    SQLModel.metadata.create_all(test_engine)

    def override():
        with Session(test_engine) as session:
            yield session

    from app.main import app
    from app.db import get_session
    app.dependency_overrides[get_session] = override

    with TestClient(app, raise_server_exceptions=True) as c:
        yield c

    app.dependency_overrides.clear()


def test_list_markers_empty(client):
    resp = client.get("/markers/")
    assert resp.status_code == 200
    # May have seeded markers; just confirm it returns a list
    assert isinstance(resp.json(), list)


def test_create_and_get_marker(client):
    resp = client.post("/markers/", json={
        "marker_id": 100, "label": "Test", "action": "home", "size_mm": 50.0
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["marker_id"] == 100
    assert data["label"] == "Test"

    resp2 = client.get("/markers/100")
    assert resp2.status_code == 200
    assert resp2.json()["action"] == "home"


def test_duplicate_marker_id_rejected(client):
    client.post("/markers/", json={"marker_id": 200, "label": "A", "action": "grip", "size_mm": 50.0})
    resp = client.post("/markers/", json={"marker_id": 200, "label": "B", "action": "wave", "size_mm": 50.0})
    assert resp.status_code == 409


def test_update_marker(client):
    client.post("/markers/", json={"marker_id": 300, "label": "Old", "action": "grip", "size_mm": 50.0})
    resp = client.patch("/markers/300", json={"label": "New"})
    assert resp.status_code == 200
    assert resp.json()["label"] == "New"


def test_delete_marker(client):
    client.post("/markers/", json={"marker_id": 400, "label": "Del", "action": "home", "size_mm": 50.0})
    resp = client.delete("/markers/400")
    assert resp.status_code == 204
    assert client.get("/markers/400").status_code == 404


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}
