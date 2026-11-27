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

    admin_token: str
    payment_link_ttl_hours: int = 72

    tg_bot_token: str | None = None
    tg_admin_chat_id: int | None = None


settings = Settings()