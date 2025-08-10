from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    telegram_bot_token: str = Field(..., alias="TELEGRAM_BOT_TOKEN")
    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")
    openai_model: str = Field("gpt-4o-mini", alias="OPENAI_MODEL")
    timezone: str = Field("Asia/Kolkata", alias="TIMEZONE")
    default_reminder_time: str = Field("09:00", alias="DEFAULT_REMINDER_TIME")
    pathik_style: bool = Field(True, alias="PATHIK_STYLE")

    model_config = SettingsConfigDict(
        env_file=[".env"],
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @staticmethod
    def from_env() -> "Settings":
        # Using Pydantic's env loading (supports .env automatically via model_config)
        return Settings()
