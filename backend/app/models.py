import enum
import secrets
from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class OrderStatus(str, enum.Enum):
    draft = "draft"
    awaiting_payment = "awaiting_payment"
    paid = "paid"
    expired = "expired"
    cancelled = "cancelled"
    refunded = "refunded"


class Vat(str, enum.Enum):
    # Смысловые ставки. Маппинг в коды Сбера сделаем в клиенте (шаг 2).
    none = "none"      # без НДС (льгота)
    vat0 = "vat0"
    vat10 = "vat10"
    vat22 = "vat22"


def gen_token() -> str:
    return secrets.token_urlsafe(24)


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    price: Mapped[int] = mapped_column(Integer)  # копейки
    vat: Mapped[Vat] = mapped_column(Enum(Vat), default=Vat.none)
    is_active: Mapped[bool] = mapped_column(default=True)


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(32))
    email: Mapped[str | None] = mapped_column(String(255))  # нужен для отправки чека

    orders: Mapped[list["Order"]] = relationship(back_populates="customer")


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    public_token: Mapped[str] = mapped_column(String(64), unique=True, index=True, default=gen_token)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    status: Mapped[OrderStatus] = mapped_column(Enum(OrderStatus), default=OrderStatus.draft, index=True)
    total: Mapped[int] = mapped_column(Integer, default=0)  # копейки
    comment: Mapped[str | None] = mapped_column(Text)

    bank_order_id: Mapped[str | None] = mapped_column(String(64), unique=True)
    bank_form_url: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    invoice_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))   

    customer: Mapped[Customer] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")
    events: Mapped[list["PaymentEvent"]] = relationship(back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"))
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"))
    # копируем название/цену/НДС: заказ не должен меняться, если поменяли товар
    name: Mapped[str] = mapped_column(String(255))
    price: Mapped[int] = mapped_column(Integer)
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    vat: Mapped[Vat] = mapped_column(Enum(Vat))

    order: Mapped[Order] = relationship(back_populates="items")


class PaymentEvent(Base):
    """Лог всех callback'ов и проверок статуса: аудит и разбор проблем."""
    __tablename__ = "payment_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int | None] = mapped_column(ForeignKey("orders.id"))
    source: Mapped[str] = mapped_column(String(32))  # callback / status_check
    payload: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    order: Mapped[Order | None] = relationship(back_populates="events")