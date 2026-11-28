from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field, model_validator

from app.config import settings
from app.models import OrderStatus, Vat


# --- товары ---
class ProductIn(BaseModel):
    sku: str = Field(max_length=64)
    name: str = Field(max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    price: int = Field(gt=0, description="копейки")
    vat: Vat = Vat.none


class ProductOut(ProductIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_active: bool


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    price: int | None = Field(default=None, gt=0)
    vat: Vat | None = None
    is_active: bool | None = None


class CatalogItemOut(BaseModel):
    """Товар на публичной витрине — без служебных полей."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    sku: str
    name: str
    description: str | None
    price: int

# --- клиенты ---
class CustomerIn(BaseModel):
    full_name: str = Field(max_length=255)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=32)


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: str | None
    phone: str | None


# --- заказы ---
class OrderItemIn(BaseModel):
    product_id: int | None = None
    # для позиции вне каталога:
    name: str | None = Field(default=None, max_length=255)
    price: int | None = Field(default=None, gt=0)
    vat: Vat | None = None
    quantity: int = Field(default=1, ge=1, le=1000)

    @model_validator(mode="after")
    def product_or_custom(self):
        if self.product_id is None and (not self.name or self.price is None or self.vat is None):
            raise ValueError("Укажи product_id или name + price + vat")
        return self


class OrderCreate(BaseModel):
    customer: CustomerIn
    items: list[OrderItemIn] = Field(min_length=1)
    comment: str | None = None


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    price: int
    quantity: int
    vat: Vat


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: OrderStatus
    total: int
    comment: str | None
    created_at: datetime
    expires_at: datetime | None
    paid_at: datetime | None
    invoice_sent_at: datetime | None
    customer: CustomerOut
    items: list[OrderItemOut]
    public_token: str = Field(exclude=True)

    @computed_field
    @property
    def pay_url(self) -> str:
        return f"{settings.public_base_url}/pay/{self.public_token}"


class PublicOrderOut(BaseModel):
    """То, что видит клиент по ссылке — без лишних данных."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: OrderStatus
    total: int
    expires_at: datetime | None
    items: list[OrderItemOut]


class PayOut(BaseModel):
    form_url: str