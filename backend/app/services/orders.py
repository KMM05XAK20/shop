import logging
import secrets
from datetime import datetime, timedelta, timezone

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.bank import BankClient, BankError, BankOrderStatus, is_paid
from app.config import settings
from app.models import Customer, Order, OrderItem, OrderStatus, PaymentEvent, Product
from app.schemas import CustomerIn, OrderCreate

log = logging.getLogger(__name__)

BANK_SESSION = timedelta(minutes=30)
# статусы, из которых заказ может стать оплаченным, если банк подтвердил
PAYABLE = (OrderStatus.awaiting_payment, OrderStatus.expired, OrderStatus.cancelled)


class OrderError(Exception):
    pass


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


async def load_order(
    session: AsyncSession,
    *,
    order_id: int | None = None,
    token: str | None = None,
    lock: bool = False,
) -> Order | None:
    q = (
        select(Order)
        .options(selectinload(Order.items), selectinload(Order.customer))
        .execution_options(populate_existing=True)
    )
    if order_id is not None:
        q = q.where(Order.id == order_id)
    if token is not None:
        q = q.where(Order.public_token == token)
    if lock:
        q = q.with_for_update(of=Order)
    return (await session.execute(q)).scalar_one_or_none()


async def _get_or_create_customer(session: AsyncSession, data: CustomerIn) -> Customer:
    q = select(Customer).where(Customer.email == data.email)
    customer = (await session.execute(q)).scalars().first()

    if customer is None:
        customer = Customer(**data.model_dump())
        session.add(customer)
    else:
        customer.full_name = data.full_name
        if data.phone:
            customer.phone = data.phone
    return customer


async def create_order(session: AsyncSession, data: OrderCreate) -> Order:
    customer = await _get_or_create_customer(session, data.customer)
    order = Order(
        customer=customer,
        comment=data.comment,
        status=OrderStatus.awaiting_payment,
        expires_at=utcnow() + timedelta(hours=settings.payment_link_ttl_hours),
    )
    session.add(order)

    total = 0
    for it in data.items:
        if it.product_id is not None:
            product = await session.get(Product, it.product_id)
            if product is None or not product.is_active:
                raise OrderError(f"Товар {it.product_id} не найден")
            name, price, vat = product.name, product.price, product.vat
        else:
            name, price, vat = it.name, it.price, it.vat

        order.items.append(OrderItem(
            product_id=it.product_id, name=name, price=price, quantity=it.quantity, vat=vat,
        ))
        total += price * it.quantity

    order.total = total
    await session.commit()
    return await load_order(session, order_id=order.id)


async def sync_with_bank(
    session: AsyncSession,
    bank: BankClient,
    order: Order,
    bank_order_id: str | None = None,
) -> None:
    """Спросить банк и отметить оплату. Заказ должен быть залочен."""
    bid = bank_order_id or order.bank_order_id
    if not bid or order.status not in PAYABLE:
        return

    status = await bank.get_status(bid)
    session.add(PaymentEvent(order_id=order.id, source="status_check", payload=status))

    if is_paid(status, order.total):
        if order.status != OrderStatus.awaiting_payment:
            log.warning("Order %s оплачен в статусе %s", order.id, order.status)
        order.status = OrderStatus.paid
        order.paid_at = utcnow()
        order.bank_order_id = bid
        log.info("Order %s paid, bank order %s", order.id, bid)
        # TODO шаг 5: уведомление в Telegram
    elif status.get("orderStatus") == BankOrderStatus.DEPOSITED:
        log.error("Order %s: сумма в банке %s != %s", order.id, status.get("amount"), order.total)


async def refresh_order(session: AsyncSession, bank: BankClient, order: Order) -> None:
    """Подтянуть статус из банка (если есть что) и проверить истечение ссылки."""
    try:
        await sync_with_bank(session, bank, order)
    except (BankError, httpx.HTTPError) as e:
        log.warning("Order %s: не удалось проверить статус: %s", order.id, e)

    if (
        order.status == OrderStatus.awaiting_payment
        and order.expires_at
        and order.expires_at < utcnow()
    ):
        order.status = OrderStatus.expired


async def start_payment(session: AsyncSession, bank: BankClient, order: Order) -> str:
    if order.status != OrderStatus.awaiting_payment:
        raise OrderError("Заказ нельзя оплатить")

    # если банковская форма ещё живая — отдаём её же
    if order.bank_order_id and order.bank_form_url:
        status = await bank.get_status(order.bank_order_id)
        if status.get("orderStatus") in (BankOrderStatus.REGISTERED, BankOrderStatus.ACS):
            return order.bank_form_url

    result_url = f"{settings.public_base_url}/pay/{order.public_token}/result"
    res = await bank.register(
        order,
        order_number=f"{order.id}-{secrets.token_hex(3)}",
        return_url=result_url,
        fail_url=result_url,
        expires_at=min(order.expires_at, utcnow() + BANK_SESSION),
    )
    order.bank_order_id = res.bank_order_id
    order.bank_form_url = res.form_url
    return res.form_url