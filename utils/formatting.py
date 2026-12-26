COUNTRY_NAMES = {"RU": "Россия", "TR": "Турция"}
COUNTRY_TITLES = {"RU": "🇷🇺 Россия", "TR": "🇹🇷 Турция"}
KITCHEN_TYPES = ("Прямая", "Угловая")
KITCHEN_EMOJI = {"Прямая": "📏", "Угловая": "📐"}


def split_kitchen_prefix(description: str) -> tuple[str | None, str]:
    for kitchen_type in KITCHEN_TYPES:
        prefix = f"[{kitchen_type}] "
        if description.startswith(prefix):
            return kitchen_type, description[len(prefix):]
    return None, description


def shorten(text: str, limit: int = 40) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"
