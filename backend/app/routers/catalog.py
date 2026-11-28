from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Product
from app.schemas import CatalogItemOut

router = APIRouter(prefix="/api/catalog", tags=["public"])


@router.get("", response_model=list[CatalogItemOut])
async def catalog(session: AsyncSession = Depends(get_session)):
    q = select(Product).where(Product.is_active.is_(True)).order_by(Product.name)
    return (await session.execute(q)).scalars().all()