import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.bank import BankClient
from app.config import settings
from app.fake_bank import FakeBankClient
from app.routers import admin, bank_callback, catalog, public

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.bank_mode == "fake":
        log.warning("BANK_MODE=fake — платежи ненастоящие!")
        app.state.bank = FakeBankClient()
    else:
        app.state.bank = BankClient()
    yield
    await app.state.bank.close()


app = FastAPI(
    title="Нова-Орто",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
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