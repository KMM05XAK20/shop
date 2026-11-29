import hashlib
import hmac
import json
import re
import ssl
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import IntEnum

import certifi
import httpx

from app.config import settings
from app.models import Order, Vat

# Коды taxType в чеке
VAT_CODES: dict[Vat, int | None] = {
    Vat.none: 0,   # без НДС
    Vat.vat0: 1,   # 0%
    Vat.vat10: 2,  # 10%
    Vat.vat22: None,  # TODO: уточнить код для 22% в доке/у поддержки
}


class BankOrderStatus(IntEnum):
    REGISTERED = 0  # создан, не оплачен
    PREAUTH = 1     # деньги захолдированы (двухстадийка)
    DEPOSITED = 2   # оплачен
    REVERSED = 3    # авторизация отменена
    REFUNDED = 4    # возврат
    ACS = 5         # идёт 3DS
    DECLINED = 6    # отклонён


class BankError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(f"[{code}] {message}")
        self.code = code
        self.message = message


@dataclass
class RegisterResult:
    bank_order_id: str
    form_url: str


def _ssl_context() -> ssl.SSLContext:
    ctx = ssl.create_default_context(cafile=certifi.where())
    if settings.bank_extra_ca:
        ctx.load_verify_locations(settings.bank_extra_ca)
    return ctx


def build_order_bundle(order: Order) -> dict:
    """Состав чека 54-ФЗ. order.items и order.customer должны быть уже загружены."""
    items = []
    for pos, it in enumerate(order.items, start=1):
        tax = VAT_CODES[it.vat]
        if tax is None:
            raise ValueError(f"Нет кода taxType для ставки {it.vat}")
        items.append({
            "positionId": str(pos),
            "name": it.name[:128],
            # ФФД 1.05: "шт"; ФФД 1.2: код 0 — уточни, какой ФФД у кассы
            "quantity": {"value": it.quantity, "measure": "шт"},
            "itemPrice": it.price,
            "itemAmount": it.price * it.quantity,
            "itemCode": str(it.product_id or f"custom-{it.id}"),
            "tax": {"taxType": tax},
            "itemAttributes": {"attributes": [
                {"name": "paymentMethod", "value": "1"},  # полная предоплата
                {"name": "paymentObject", "value": "1"},  # товар
            ]},
        })

    customer = {}
    if order.customer.email:
        customer["email"] = order.customer.email
    if order.customer.phone:
        customer["phone"] = re.sub(r"\D", "", order.customer.phone)

    return {"customerDetails": customer, "cartItems": {"items": items}}


def verify_callback(params: dict[str, str]) -> bool:
    """Проверка checksum callback'а (симметричный ключ, HMAC-SHA256)."""
    checksum = params.get("checksum")
    if not checksum:
        return False
    data = "".join(
        f"{k};{v};"
        for k, v in sorted(params.items())
        if k not in ("checksum", "sign_alias")
    )
    expected = hmac.new(
        settings.bank_callback_secret.encode(),
        data.encode(),
        hashlib.sha256,
    ).hexdigest().upper()
    return hmac.compare_digest(expected, checksum.upper())


class BankClient:
    def __init__(self) -> None:
        self._http = httpx.AsyncClient(
            base_url=settings.bank_api_url,
            timeout=20,
            verify=_ssl_context(),
        )

    async def close(self) -> None:
        await self._http.aclose()

    async def _call(self, method: str, params: dict) -> dict:
        data = {
            "userName": settings.bank_username,
            "password": settings.bank_password,
            **params,
        }
        resp = await self._http.post(method, data=data)
        resp.raise_for_status()
        body = resp.json()
        code = str(body.get("errorCode", "0"))
        if code != "0":
            raise BankError(code, body.get("errorMessage", ""))
        return body

    async def register(
        self,
        order: Order,
        *,
        order_number: str,
        return_url: str,
        fail_url: str,
        expires_at: datetime,
    ) -> RegisterResult:
        # orderNumber уникален в рамках магазина: при повторной регистрации нужен новый
        ttl = int((expires_at - datetime.now(timezone.utc)).total_seconds())
        params = {
            "orderNumber": order_number,
            "amount": order.total,
            "currency": "643",
            "language": "ru",
            "returnUrl": return_url,
            "failUrl": fail_url,
            "description": f"Заказ №{order.id}",
            "sessionTimeoutSecs": max(ttl, 1200),
            "orderBundle": json.dumps(build_order_bundle(order), ensure_ascii=False),
        }
        if settings.bank_tax_system is not None:
            params["taxSystem"] = settings.bank_tax_system

        body = await self._call("register.do", params)
        return RegisterResult(bank_order_id=body["orderId"], form_url=body["formUrl"])

    async def get_status(self, bank_order_id: str) -> dict:
        return await self._call("getOrderStatusExtended.do", {"orderId": bank_order_id})


def is_paid(status: dict, expected_amount: int) -> bool:
    return (
        status.get("orderStatus") == BankOrderStatus.DEPOSITED
        and int(status.get("amount", -1)) == expected_amount
    )


class DisabledBankClient:
    """BANK_MODE=off: сайт работает, оплата выключена (пока нет доступа к банку)."""

    async def close(self) -> None:
        pass

    async def register(self, *args, **kwargs) -> RegisterResult:
        raise BankError("off", "Оплата временно недоступна")

    async def get_status(self, bank_order_id: str) -> dict:
        raise BankError("off", "Оплата временно недоступна")