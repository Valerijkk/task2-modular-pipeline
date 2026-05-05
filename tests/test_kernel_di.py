"""Сборка приложения: модули реально достают зависимости через контейнер."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "modules.json"


@pytest.fixture()
def client():
    from app.kernel import create_app

    return TestClient(create_app(CONFIG))


def test_все_модули_подняты_в_порядке_зависимостей(client) -> None:
    resp = client.get("/_modules").json()
    assert resp["initialized"] == ["audit", "storage", "report", "validator"]


def test_сценарий_storage_и_report_работают_через_общий_DI(client) -> None:
    # storage пишет, report читает — оба должны видеть один и тот же DataStore.
    client.post("/items", json={"name": "молоток"})
    client.post("/items", json={"name": "гвоздь"})
    assert client.get("/report").json() == {"total": 2, "with_name": 2}


def test_validator_отклоняет_пустые_данные_и_пишет_в_audit(client) -> None:
    bad = client.post("/items/validated", json={})
    assert bad.status_code == 422
    audit = client.get("/audit").json()["entries"]
    assert any("отклонено" in e for e in audit)
