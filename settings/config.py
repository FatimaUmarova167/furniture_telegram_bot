from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    bot_token: str = Field(default="", validation_alias="BOT_TOKEN")
    admin_ids_raw: str = Field(default="", validation_alias="ADMIN_IDS")
    order_contacts: str = Field(
        default="", validation_alias="ORDER_CONTACTS"
    )
    whatsapp_url: str = Field(default="", validation_alias="WHATSAPP_URL")
    telegram_url: str = Field(default="", validation_alias="TELEGRAM_URL")
    instagram_url: str = Field(default="", validation_alias="INSTAGRAM_URL")
    database_url: str = Field(default="", validation_alias="DATABASE_URL")

    @field_validator(
        "bot_token",
        "order_contacts",
        "whatsapp_url",
        "telegram_url",
        "instagram_url",
        "database_url",
    )
    @classmethod
    def _strip(cls, value: str) -> str:
        return value.strip()

    @property
    def admin_ids(self) -> list[int]:
        return [
            int(item.strip())
            for item in self.admin_ids_raw.split(",")
            if item.strip()
        ]


settings = Settings()

# Константы оставлены для совместимости с существующими импортами
BOT_TOKEN = settings.bot_token
ADMIN_IDS = settings.admin_ids
ORDER_CONTACTS = settings.order_contacts
WHATSAPP_URL = settings.whatsapp_url
TELEGRAM_URL = settings.telegram_url
INSTAGRAM_URL = settings.instagram_url
