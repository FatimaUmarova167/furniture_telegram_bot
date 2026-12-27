import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

ADMIN_IDS = [
    int(admin_id)
    for admin_id in os.getenv("ADMIN_IDS", "").split(",")
    if admin_id.strip()
]

ABOUT_TEXT = os.getenv("ABOUT_TEXT", "").strip()
COOPERATION_TEXT = os.getenv("COOPERATION_TEXT", "").strip()
ORDER_CONTACTS = os.getenv("ORDER_CONTACTS", "").strip()
WHATSAPP_URL = os.getenv("WHATSAPP_URL", "").strip()
TELEGRAM_URL = os.getenv("TELEGRAM_URL", "").strip()
INSTAGRAM_URL = os.getenv("INSTAGRAM_URL", "").strip()