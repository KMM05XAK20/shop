from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse

from app.bank import BankOrderStatus
from app.deps import get_bank

router = APIRouter(prefix="/api/fake-bank", tags=["fake-bank"])


def _get(bank, bid: str) -> dict:
    o = bank.orders.get(bid)
    if o is None:
        raise HTTPException(404, "Нет такого заказа в фейковом банке")
    return o


@router.get("/{bid}", response_class=HTMLResponse)
async def fake_form(bid: str, bank=Depends(get_bank)):
    o = _get(bank, bid)
    return f"""
    <html><body style="font-family:sans-serif;max-width:400px;margin:60px auto">
      <h2>Тестовая оплата</h2>
      <p>Заказ: {o['orderNumber']}</p>
      <p>Сумма: <b>{o['amount'] / 100:.2f} ₽</b></p>
      <p>
        <a href="/api/fake-bank/{bid}/ok">✅ Оплатить</a> &nbsp;
        <a href="/api/fake-bank/{bid}/fail">❌ Отклонить</a>
      </p>
    </body></html>
    """


@router.get("/{bid}/ok")
async def fake_ok(bid: str, bank=Depends(get_bank)):
    o = _get(bank, bid)
    o["orderStatus"] = BankOrderStatus.DEPOSITED
    return RedirectResponse(o["returnUrl"], status_code=303)


@router.get("/{bid}/fail")
async def fake_fail(bid: str, bank=Depends(get_bank)):
    o = _get(bank, bid)
    o["orderStatus"] = BankOrderStatus.DECLINED
    return RedirectResponse(o["failUrl"], status_code=303)