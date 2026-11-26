from pydantic_settings import BaseSettings, SettingsConfigDict


API = API

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    public_base_url: str

    bank_api_url: API
    bank_username: str
    bank_password: str
    bank_callback_secret: str

    admin_token: str
    payment_ttl_hours: int = 72


settings = Settings()
