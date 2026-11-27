import logging

import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.bank import BankClient, BankError
from app.db import get_session
from app.deps import get_bank
from app.schemas import PayOut, PublicOrderOut
from app.services.orders import OrderError, load_order, refresh_order, start_payment

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/pay", tags=["public"])


async def _locked(session: AsyncSession, token: str):
    order = await load_order(session, token=token, lock=True)
    if order is None:
        raise HTTPException(404, "Заказ не найден")
    return order


@router.get("/{token}", response_model=PublicOrderOut)
async def get_public_order(
    token: str,
    session: AsyncSession = Depends(get_session),
    bank: BankClient = Depends(get_bank),
):
    order = await _locked(session, token)
    await refresh_order(session, bank, order)
    await session.commit()
    return order


@router.post("/{token}", response_model=PayOut)
async def pay(
    token: str,
    session: AsyncSession = Depends(get_session),
    bank: BankClient = Depends(get_bank),
):
    order = await _locked(session, token)
    await refresh_order(session, bank, order)
    try:
        form_url = await start_payment(session, bank, order)
    except OrderError as e:
        await session.commit()  # сохранить обновлённый статус (paid/expired)
        raise HTTPException(409, str(e))
    except (BankError, httpx.HTTPError) as e:
        await session.rollback()
        log.error("Order %s: ошибка регистрации в банке: %s", order.id, e)
        raise HTTPException(502, "Банк временно недоступен, попробуйте позже")
    await session.commit()
    return PayOut(form_url=form_url)