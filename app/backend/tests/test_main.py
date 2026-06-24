from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


def test_unhandled_exception_returns_500_without_traceback() -> None:
    with TestClient(app, raise_server_exceptions=False) as client:
        with patch(
            "app.api.routes.plan._load_seed_tasks",
            side_effect=RuntimeError("boom"),
        ):
            response = client.get("/api/plan/seed")

    assert response.status_code == 500
    payload = response.json()
    assert payload["detail"] == "Внутренняя ошибка сервера."
    assert "traceback" not in response.text.lower()
    assert "boom" not in response.text
