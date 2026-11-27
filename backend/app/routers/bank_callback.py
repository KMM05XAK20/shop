import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.bank import BankClient, verify_callback
from app.db import get_session
from app.deps import get_bank
from app.models import PaymentEvent
from app.services.orders import load_order, sync_with_bank

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/bank", tags=["bank"])


@router.get("/callback")
async def bank_callback(
    request: Request,
    session: AsyncSession = Depends(get_session),
    bank: BankClient = Depends(get_bank),
):
    params = dict(request.query_params)
    if not verify_callback(params):
        log.warning("Callback с неверной подписью: %s", params)
        raise HTTPException(400, "bad checksum")

    try:
        order_id = int(params.get("orderNumber", "").split("-")[0])
    except ValueError:
        raise HTTPException(400, "bad orderNumber")

    order = await load_order(session, order_id=order_id, lock=True)
    session.add(PaymentEvent(order_id=order.id if order else None, source="callback", payload=params))

    if order and params.get("operation") == "deposited" and params.get("status") == "1":
        # ошибка банка тут -> 500 -> банк повторит callback
        await sync_with_bank(session, bank, order, bank_order_id=params.get("mdOrder"))

    await session.commit()
    return {"ok": True}