"""Общие фикстуры для тестов сервиса заказов."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from orders.db import Base, get_session
from orders.main import app


@pytest.fixture
def client(tmp_path):
    """Тестовый клиент с временной базой данных (файл в tmp_path)."""
    db_path = tmp_path / "test_orders.db"
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_session():
        with TestingSessionLocal() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def order_payload():
    """Пример правильного заказа для тестов."""
    return {"account_id": 1, "item": "book", "quantity": 2}


@pytest.fixture(autouse=True)
def mock_ensure_account_exists(monkeypatch):
    """Автоматически подменяет проверку аккаунта, чтобы тесты не ходили в сеть."""

    def mock_check(account_id: int) -> None:
        return None  # Всегда говорим, что аккаунт существует

    monkeypatch.setattr("orders.api.ensure_account_exists", mock_check)
