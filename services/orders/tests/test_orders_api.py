"""Заведомо падающий тест

СЕЙЧАС ОН ПРОПУСКАЕТСЯ. Снимите строку со skip ниже, запустите проверки
и убедитесь, что тест падает. Это нормальное и правильное состояние:
сначала появляется тест, который описывает нужное поведение, и только
потом — код, который заставляет его пройти.

"""

import pytest
from fastapi.testclient import TestClient

from orders.main import app

client = TestClient(app)


def test_create_order_returns_201(client):
    payload = {"account_id": 1, "item": "Кофемолка", "quantity": 2}

    response = client.post("/orders", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["account_id"] == payload["account_id"]
    assert body["item"] == payload["item"]
    assert body["quantity"] == payload["quantity"]


@pytest.mark.parametrize(
    "broken_field",
    [
        {"quantity": 0},
        {"quantity": -1},
        {"quantity": "not-a-number"},
        {"item": None},
        {"account_id": None},
    ],
)
def test_invalid_payload_returns_422(client, order_payload, broken_field):
    payload = order_payload | broken_field

    response = client.post("/orders", json=payload)

    assert response.status_code == 422


def test_get_order_by_id_returns_200(client):
    # Сначала создаем заказ
    payload = {"account_id": 1, "item": "Кофемолка", "quantity": 2}
    create_response = client.post("/orders", json=payload)
    order_id = create_response.json()["id"]

    # Теперь запрашиваем его по ID
    response = client.get(f"/orders/{order_id}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == order_id
    assert body["item"] == payload["item"]
    assert body["account_id"] == payload["account_id"]


def test_get_order_not_found_returns_404(client):
    response = client.get("/orders/99999")
    assert response.status_code == 404
