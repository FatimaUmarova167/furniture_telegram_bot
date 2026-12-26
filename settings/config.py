import os

from dotenv import load_dotenv

load_dotenv()


def _env(name: str) -> str:
    return os.getenv(name, "").strip()


BOT_TOKEN = _env("BOT_TOKEN")

ADMIN_IDS = [
    int(admin_id)
    for admin_id in os.getenv("ADMIN_IDS", "").split(",")
    if admin_id.strip()
]

ORDER_CONTACTS = _env("ORDER_CONTACTS")
WHATSAPP_URL = _env("WHATSAPP_URL")
TELEGRAM_URL = _env("TELEGRAM_URL")
INSTAGRAM_URL = _env("INSTAGRAM_URL")
