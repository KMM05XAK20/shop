from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_ignore_empty=True,
        extra="ignore",
    )

    database_url: str
    public_base_url: str

    bank_api_url: str = "https://3dsec.sberbank.ru/payment/rest/"
    bank_username: str
    bank_password: str
    bank_callback_secret: str

    bank_mode: str = "real"
    api_base_url: str = "http://localhost:8000"

    bank_callback_secret: str
    bank_extra_ca: str | None = None    # путь к сертификату НУЦ, если TLS к банку не проходит
    bank_tax_system: int | None = None  # 0 ОСН, 1 УСН доходы, 2 УСН доходы-расходы, 5 ПСН

    admin_token: str
    payment_link_ttl_hours: int = 72

    tg_bot_token: str | None = None
    tg_admin_chat_id: int | None = None


settings = Settings()