from fastapi.testclient import TestClient

import app.main as main_module


def test_health_returns_database_ready_when_check_succeeds(monkeypatch) -> None:
    monkeypatch.setattr(main_module, "check_database_connection", lambda: True)
    client = TestClient(main_module.create_app())

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "ready",
        "version": "configured",
    }


def test_health_returns_database_unavailable_when_check_fails(monkeypatch) -> None:
    monkeypatch.setattr(main_module, "check_database_connection", lambda: False)
    client = TestClient(main_module.create_app())

    response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "degraded",
        "database": "unavailable",
        "version": "configured",
    }
