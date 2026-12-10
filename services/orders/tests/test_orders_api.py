"""Заведомо падающий тест

СЕЙЧАС ОН ПРОПУСКАЕТСЯ. Снимите строку со skip ниже, запустите проверки
и убедитесь, что тест падает. Это нормальное и правильное состояние:
сначала появляется тест, который описывает нужное поведение, и только
потом — код, который заставляет его пройти.

"""

import pytest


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


def test_list_orders_by_account_returns_200(client, order_payload):
    client.post("/orders", json=order_payload)
    client.post("/orders", json={**order_payload, "item": "second"})
    response = client.get(f"/orders?account_id={order_payload['account_id']}")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_list_orders_empty_returns_200(client):
    response = client.get("/orders?account_id=999")
    assert response.status_code == 200
    assert response.json() == []


def test_list_orders_respects_limit(client, order_payload):
    for i in range(3):
        client.post("/orders", json={**order_payload, "item": f"item{i}"})
    response = client.get(f"/orders?account_id={order_payload['account_id']}&limit=2")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_create_order_with_nonexistent_account_returns_404(client, monkeypatch):
    from fastapi import HTTPException, status

    def mock_check(account_id: int) -> None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"account {account_id} not found",
        )

    monkeypatch.setattr("orders.api.ensure_account_exists", mock_check)

    payload = {"account_id": 99999, "item": "Кофемолка", "quantity": 2}
    response = client.post("/orders", json=payload)
    assert response.status_code == 404


def test_create_order_with_accounts_service_unavailable_returns_503(client, monkeypatch):
    from fastapi import HTTPException, status

    def mock_check(account_id: int) -> None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Сервис клиентов не отвечает",
        )

    monkeypatch.setattr("orders.api.ensure_account_exists", mock_check)

    payload = {"account_id": 1, "item": "Кофемолка", "quantity": 2}
    response = client.post("/orders", json=payload)
    assert response.status_code == 503


def test_create_order_when_accounts_down_returns_503(client, order_payload, monkeypatch):
    from fastapi import HTTPException, status

    from orders import api

    def raise_service_unavailable(*args, **kwargs):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Сервис клиентов не отвечает",
        )

    # Подменяем функцию ensure_account_exists прямо в модуле api
    monkeypatch.setattr(api, "ensure_account_exists", raise_service_unavailable)

    response = client.post("/orders", json=order_payload)

    assert response.status_code == 503
    assert response.json()["detail"] == "Сервис клиентов не отвечает"
