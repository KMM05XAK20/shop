import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.bank import BankClient, DisabledBankClient
from app.config import settings
from app.fake_bank import FakeBankClient
from app.routers import admin, bank_callback, catalog, public

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__)


def make_bank():
    if settings.bank_mode == "fake":
        log.warning("BANK_MODE=fake — платежи ненастоящие!")
        return FakeBankClient()
    if settings.bank_mode == "off":
        log.warning("BANK_MODE=off — оплата выключена")
        return DisabledBankClient()
    return BankClient()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.bank = make_bank()
    yield
    await app.state.bank.close()


app = FastAPI(
    title="Нова-Орто",
    # в проде Swagger закрыт
    docs_url=None if settings.is_prod else "/api/docs",
    redoc_url=None,
    openapi_url=None if settings.is_prod else "/api/openapi.json",
    lifespan=lifespan,
)

app.include_router(admin.router)
app.include_router(public.router)
app.include_router(catalog.router)
app.include_router(bank_callback.router)

if settings.bank_mode == "fake":
    from app.routers import fake_bank
    app.include_router(fake_bank.router)


@app.get("/api/health")
async def health():
    return {"ok": True}