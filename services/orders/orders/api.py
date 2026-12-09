"""Запросы, которые умеет обрабатывать сервис заказов."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from orders.db import get_session
from orders.models import Order
from orders.schemas import OrderCreate, OrderRead

router = APIRouter(prefix="/orders", tags=["Заказы"])


@router.post(
    "",
    response_model=OrderRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать заказ",
)
def create_order(payload: OrderCreate, session: Session = Depends(get_session)) -> Order:
    order = Order(**payload.model_dump())
    session.add(order)
    session.commit()
    session.refresh(order)
    return order


@router.get("", response_model=list[OrderRead])
def list_orders(
    account_id: int,
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_session),
):
    return db.query(Order).filter(Order.account_id == account_id).limit(limit).all()
