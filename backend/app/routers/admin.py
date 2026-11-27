import logging

import aiosmtplib
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import require_admin
from app.db import get_session
from app.mailer import send_invoice
from app.models import Order, OrderStatus, Product
from app.schemas import OrderCreate, OrderOut, ProductIn, ProductOut, ProductUpdate
from app.services.orders import OrderError, create_order, load_order, utcnow

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/ping")
async def ping():
    """Проверка токена при входе в админку."""
    return {"ok": True}


# --- товары ---
@router.post("/products", response_model=ProductOut, status_code=201)
async def add_product(data: ProductIn, session: AsyncSession = Depends(get_session)):
    product = Product(**data.model_dump())
    session.add(product)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(409, "Такой артикул уже есть")
    return product


@router.get("/products", response_model=list[ProductOut])
async def list_products(session: AsyncSession = Depends(get_session)):
    res = await session.execute(select(Product).order_by(Product.id))
    return res.scalars().all()


@router.patch("/products/{product_id}", response_model=ProductOut)
async def update_product(
    product_id: int, data: ProductUpdate, session: AsyncSession = Depends(get_session)
):
    product = await session.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "Товар не найден")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    await session.commit()
    return product


# --- заказы ---
@router.post("/orders", response_model=OrderOut, status_code=201)
async def add_order(data: OrderCreate, session: AsyncSession = Depends(get_session)):
    try:
        return await create_order(session, data)
    except OrderError as e:
        await session.rollback()
        raise HTTPException(400, str(e))


@router.get("/orders", response_model=list[OrderOut])
async def list_orders(
    status: OrderStatus | None = None,
    limit: int = 50,
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
):
    q = (
        select(Order)
        .options(selectinload(Order.items), selectinload(Order.customer))
        .order_by(Order.id.desc())
        .limit(min(limit, 200))
        .offset(offset)
    )
    if status:
        q = q.where(Order.status == status)
    res = await session.execute(q)
    return res.scalars().all()


@router.get("/orders/{order_id}", response_model=OrderOut)
async def get_order(order_id: int, session: AsyncSession = Depends(get_session)):
    order = await load_order(session, order_id=order_id)
    if order is None:
        raise HTTPException(404, "Заказ не найден")
    return order


@router.post("/orders/{order_id}/cancel", response_model=OrderOut)
async def cancel_order(order_id: int, session: AsyncSession = Depends(get_session)):
    order = await load_order(session, order_id=order_id, lock=True)
    if order is None:
        raise HTTPException(404, "Заказ не найден")
    if order.status != OrderStatus.awaiting_payment:
        raise HTTPException(409, f"Нельзя отменить заказ в статусе {order.status.value}")
    order.status = OrderStatus.cancelled
    await session.commit()
    return order


@router.post("/orders/{order_id}/send-invoice", response_model=OrderOut)
async def send_invoice_ep(order_id: int, session: AsyncSession = Depends(get_session)):
    order = await load_order(session, order_id=order_id, lock=True)
    if order is None:
        raise HTTPException(404, "Заказ не найден")
    if order.status != OrderStatus.awaiting_payment:
        raise HTTPException(409, f"Счёт не отправить: заказ в статусе {order.status.value}")
    if not order.customer.email:
        raise HTTPException(400, "У клиента нет email")

    try:
        await send_invoice(order)
    except (aiosmtplib.SMTPException, OSError) as e:
        log.error("Order %s: письмо не отправлено: %s", order.id, e)
        raise HTTPException(502, "Не удалось отправить письмо")

    order.invoice_sent_at = utcnow()
    await session.commit()
    return order