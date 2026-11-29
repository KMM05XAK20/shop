from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_ignore_empty=True,
        extra="ignore",
    )

    env: str = "dev"  # dev | prod

    database_url: str
    public_base_url: str
    api_base_url: str = "http://localhost:8000"  # нужен только фейковому банку

    # --- банк ---
    bank_mode: str = "real"  # real | fake | off
    bank_api_url: str = "https://3dsec.sberbank.ru/payment/rest/"
    bank_username: str = ""
    bank_password: str = ""
    bank_callback_secret: str = ""
    bank_extra_ca: str | None = None    # путь к сертификату НУЦ, если TLS к банку не проходит
    bank_tax_system: int | None = None  # 0 ОСН, 1 УСН доходы, 2 УСН доходы-расходы, 5 ПСН

    # --- админка / заказы ---
    admin_token: str
    payment_link_ttl_hours: int = 72

    # --- почта ---
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_security: str = "none"        # none | starttls | ssl
    mail_from: str = "noreply@example.ru"
    mail_reply_to: str | None = None

    # --- магазин (для писем) ---
    brand_name: str = "Нова-Орто"
    company_legal_name: str = ""
    company_inn: str = ""
    company_ogrn: str = ""
    company_phone: str = ""

    # --- telegram (на будущее) ---
    tg_bot_token: str | None = None
    tg_admin_chat_id: int | None = None

    @property
    def is_prod(self) -> bool:
        return self.env == "prod"

    @model_validator(mode="after")
    def check(self):
        if self.bank_mode not in ("real", "fake", "off"):
            raise ValueError("BANK_MODE должен быть real | fake | off")
        if self.bank_mode == "real" and not (
            self.bank_username and self.bank_password and self.bank_callback_secret
        ):
            raise ValueError("BANK_MODE=real: нужны BANK_USERNAME, BANK_PASSWORD, BANK_CALLBACK_SECRET")
        if self.is_prod:
            if self.bank_mode == "fake":
                raise ValueError("BANK_MODE=fake запрещён в проде")
            if len(self.admin_token) < 32:
                raise ValueError("ADMIN_TOKEN в проде — минимум 32 символа")
        return self


settings = Settings()