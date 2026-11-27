import uuid

from app.bank import BankOrderStatus, RegisterResult
from app.config import settings
from app.models import Order


class FakeBankClient:
    """Имитация шлюза для локальной разработки. Состояние в памяти, сбрасывается при рестарте."""

    def __init__(self) -> None:
        self.orders: dict[str, dict] = {}

    async def close(self) -> None:
        pass

    async def register(self, order: Order, *, order_number, return_url, fail_url, expires_at) -> RegisterResult:
        bid = str(uuid.uuid4())
        self.orders[bid] = {
            "orderNumber": order_number,
            "amount": order.total,
            "orderStatus": BankOrderStatus.REGISTERED,
            "returnUrl": return_url,
            "failUrl": fail_url,
        }
        return RegisterResult(bank_order_id=bid, form_url=f"{settings.api_base_url}/api/fake-bank/{bid}")

    async def get_status(self, bank_order_id: str) -> dict:
        o = self.orders.get(bank_order_id)
        if o is None:
            # после рестарта заказа нет: считаем протухшим, зарегистрируется новый
            return {"errorCode": "0", "orderStatus": int(BankOrderStatus.DECLINED), "amount": 0}
        return {
            "errorCode": "0",
            "orderStatus": int(o["orderStatus"]),
            "amount": o["amount"],
            "orderNumber": o["orderNumber"],
        }