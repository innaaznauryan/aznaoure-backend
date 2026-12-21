import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth.user import get_current_user
from app.auth.admin import get_current_admin
from app.models.user import User
from app.repositories.order_repository import OrderRepository
from app.utils.email_utils import (
    send_order_stakeholder_email,
    send_order_confirmation_email,
)
from app.schemas.order import (
    OrderCreate,
    OrderListResponse,
    OrderResponse,
    OrderUpdateStatus,
)

router = APIRouter()
logger = logging.getLogger(__name__)


def get_order_repository(db: Session = Depends(get_db)) -> OrderRepository:
    return OrderRepository(db)


@router.get("/", response_model=list[OrderListResponse])
def list_orders(
    skip: int = 0,
    limit: int = 100,
    repo: OrderRepository = Depends(get_order_repository),
    current_user: User = Depends(get_current_user),
):
    return repo.get_all(current_user.id, skip=skip, limit=limit)

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    repo: OrderRepository = Depends(get_order_repository),
    current_user: User = Depends(get_current_user),
):
    order = repo.get_by_id(order_id, current_user.id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    return order


# Temporarily disabled.
# @router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    repo: OrderRepository = Depends(get_order_repository),
    current_user: User = Depends(get_current_user),
):
    order = repo.create(current_user.id, order_data)

    try:
        send_order_stakeholder_email(order)
    except Exception:
        logger.exception("Failed to notify stakeholders for order %s", order.id)

    try:
        send_order_confirmation_email(current_user.email, order)
    except Exception:
        logger.exception("Failed to send confirmation email for order %s", order.id)
    return order

@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    status_update: OrderUpdateStatus,
    repo: OrderRepository = Depends(get_order_repository),
    current_user: User = Depends(get_current_admin),
):
    order = repo.get_by_id_admin(order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    return repo.update_status(order, status_update.status)
