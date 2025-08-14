from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # явно подключаем .env
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    TG_API_TOKEN: str
    CHAT_ID: int
    REDIS_URL: str
    LINK_TTL_SECONDS: int = 60 * 60 * 24 * 30


settings = Settings()  # type: ignore
