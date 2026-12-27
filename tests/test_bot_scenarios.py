from aiogram.methods import SendMessage

from database.crud import CrudFurniture
from keyboard.callbacks import (
    AdminCB,
    CategoryCB,
    CategoryTypeCB,
    CountryCB,
    KitchenTypeCB,
    MenuCB,
)
from tests.bot_case import ADMIN_ID, USER_ID, BotCase


def _buttons(case: BotCase, action: str):
    prefix = f"admin:{action}:"
    return [
        b
        for b in case.inline_buttons()
        if b.callback_data and b.callback_data.startswith(prefix)
    ]


async def test_start_menu_and_info_screens():
    case = BotCase()
    await case.msg(USER_ID, "/start")
    assert any("Добро пожаловать" in t for t in case.sent_texts())
    assert not any("номер телефона" in t for t in case.sent_texts())
    assert len(case.inline_buttons()) == 11

    case.clear()
    await case.cb(USER_ID, MenuCB(action="about").pack())
    about = case.edited_texts()[-1]
    assert "О компании" in about
    assert "+7 999 000-00-00" in about
    assert 'href="https://wa.me/79990000000"' in about
    assert any(
        b.callback_data == MenuCB(action="main").pack()
        for b in case.inline_buttons()
    )

    case.clear()
    await case.cb(USER_ID, MenuCB(action="cooperation").pack())
    assert "Сотрудничество" in case.edited_texts()[-1]


async def test_category_navigation_pagination_and_card():
    crud = CrudFurniture()
    categories = {c.name: c for c in await crud.get_categories()}
    kitchen = categories["Кухонная мебель"]
    for i in range(6):
        item = await crud.create_furniture(
            f"[Прямая] Кухня {i}", kitchen.name, "RU"
        )
        if i == 0:
            await crud.add_photos_to_furniture(item.id, ["photo_a"])

    case = BotCase()
    await case.cb(USER_ID, CategoryCB(category_id=kitchen.id).pack())
    assert any("Выберите тип кухни" in t for t in case.edited_texts())

    case.clear()
    await case.cb(
        USER_ID,
        KitchenTypeCB(
            category_id=kitchen.id, kitchen_type="Прямая"
        ).pack(),
    )
    assert any("Показано 3 из 6 товаров" in t for t in case.sent_texts())
    cards = [
        t
        for t in case.sent_texts()
        if "Категория:" in t and "Описание:" in t
    ]
    assert len(cards) == 3
    assert "Тип кухни:" in cards[0]
    assert "Страна:" in cards[0] and "Россия" in cards[0]
    assert "WhatsApp:" in cards[0] and "Telegram:" in cards[0]
    assert "Instagram:" in cards[0]

    card_messages = [
        m
        for m in case.session.requests
        if isinstance(m, SendMessage)
        and m.text
        and "Категория:" in m.text
        and "Описание:" in m.text
    ]
    assert len(card_messages) == 3
    for message in card_messages:
        button = message.reply_markup.inline_keyboard[0][0]
        assert button.text == "⬅️ Назад"
        assert button.callback_data == CategoryCB(
            category_id=kitchen.id
        ).pack()

    next_button = next(
        b for b in case.inline_buttons() if (b.text or "") == "▶️"
    )
    case.clear()
    await case.cb(USER_ID, next_button.callback_data)
    assert any("Показано 3 из 6 товаров" in t for t in case.sent_texts())
    assert any(
        "2/2" == (b.text or "") for b in case.inline_buttons()
    )


async def test_admin_guard_and_panel():
    case = BotCase()
    await case.msg(USER_ID, "/admin_panel")
    assert any("Доступ запрещен" in t for t in case.sent_texts())

    case.clear()
    await case.cb(USER_ID, MenuCB(action="settings").pack())
    assert any("Доступ запрещен" in (a.text or "") for a in case.answered())

    case.clear()
    await case.msg(ADMIN_ID, "/admin_panel")
    assert any("Панель администратора" in t for t in case.sent_texts())


async def test_add_category_preview_save_and_duplicate():
    case = BotCase()
    await case.cb(ADMIN_ID, AdminCB(action="add_category").pack())
    await case.msg(ADMIN_ID, "Тест категория")
    await case.cb(
        ADMIN_ID, CategoryTypeCB(category_type="country").pack()
    )
    await case.cb(ADMIN_ID, "category_skip")
    assert any(
        "Предпросмотр новой категории" in t for t in case.sent_texts()
    )

    case.clear()
    await case.cb(ADMIN_ID, "save_category")
    assert any("Категория добавлена" in t for t in case.sent_texts())
    crud = CrudFurniture()
    assert any(
        c.name == "Тест категория" for c in await crud.get_categories()
    )

    await case.cb(ADMIN_ID, AdminCB(action="add_category").pack())
    await case.msg(ADMIN_ID, "Тест категория")
    await case.cb(
        ADMIN_ID, CategoryTypeCB(category_type="country").pack()
    )
    await case.cb(ADMIN_ID, "category_skip")
    case.clear()
    await case.cb(ADMIN_ID, "save_category")
    assert any("уже существует" in t for t in case.sent_texts())


async def test_add_furniture_photo_limit_and_save():
    crud = CrudFurniture()
    categories = {c.name: c for c in await crud.get_categories()}
    kitchen = categories["Кухонная мебель"]

    case = BotCase()
    await case.cb(ADMIN_ID, AdminCB(action="add_furniture").pack())
    await case.cb(ADMIN_ID, CategoryCB(category_id=kitchen.id).pack())
    assert any("Выберите тип кухни" in t for t in case.sent_texts())
    await case.cb(
        ADMIN_ID,
        KitchenTypeCB(
            category_id=kitchen.id, kitchen_type="Прямая"
        ).pack(),
    )
    await case.msg(ADMIN_ID, "Кухня тест")

    for _ in range(10):
        await case.photo(ADMIN_ID)
    case.clear()
    await case.photo(ADMIN_ID)
    assert any("лимит" in t.lower() for t in case.sent_texts())

    case.clear()
    await case.msg(ADMIN_ID, "Завершить добавление")
    summary = "\n".join(case.sent_texts())
    assert "Мебель успешно добавлена" in summary
    assert "Тип кухни: Прямая" in summary
    assert "Страна:" in summary and "Россия" in summary
    assert "Фотографий: 10" in summary

    items = await crud.get_furniture_list(
        kitchen.id, country="RU", kitchen_type="Прямая"
    )
    saved = next((x for x in items if x.description == "[Прямая] Кухня тест"), None)
    assert saved is not None
    assert len(await crud.get_photos(saved.id)) == 10


async def test_add_furniture_country_and_cancel_panel_state():
    crud = CrudFurniture()
    categories = {c.name: c for c in await crud.get_categories()}
    bedroom = categories["Спальная мебель"]

    case = BotCase()
    await case.cb(ADMIN_ID, AdminCB(action="add_furniture").pack())
    await case.cb(ADMIN_ID, CategoryCB(category_id=bedroom.id).pack())
    case.clear()
    await case.cb(
        ADMIN_ID, CountryCB(category_id=bedroom.id, country="TR").pack()
    )
    assert any("Турция" in t for t in case.sent_texts())

    case.clear()
    await case.msg(ADMIN_ID, "/admin_panel")
    assert any("Действие отменено." in t for t in case.sent_texts())
    assert any("Панель администратора" in t for t in case.sent_texts())

    await case.cb(ADMIN_ID, AdminCB(action="add_furniture").pack())
    await case.cb(ADMIN_ID, CategoryCB(category_id=bedroom.id).pack())
    case.clear()
    await case.msg(ADMIN_ID, "отменить")
    assert any("Добавление мебели отменено." in t for t in case.sent_texts())
    assert any("Панель администратора" in t for t in case.sent_texts())


async def test_delete_furniture_flow_and_stale_button():
    crud = CrudFurniture()
    categories = {c.name: c for c in await crud.get_categories()}
    kitchen = categories["Кухонная мебель"]
    item = await crud.create_furniture_with_photos(
        "[Прямая] Кухня для удаления", kitchen.name, "RU", ["p1", "p2"]
    )

    case = BotCase()
    await case.cb(ADMIN_ID, AdminCB(action="delete_furniture").pack())
    category_buttons = _buttons(case, "delete_category")
    assert any(
        "Кухонная мебель (1)" in (b.text or "") for b in category_buttons
    )

    await case.cb(ADMIN_ID, category_buttons[0].callback_data)
    item_buttons = _buttons(case, "delete_item")
    assert len(item_buttons) == 1
    await case.cb(ADMIN_ID, item_buttons[0].callback_data)
    assert "Удалить эту мебель?" in case.edited_texts()[-1]

    cancel = next(
        b for b in case.inline_buttons() if (b.text or "") == "❌ Отменить"
    )
    case.clear()
    await case.cb(ADMIN_ID, cancel.callback_data)
    assert any("Удаление отменено." in t for t in case.edited_texts())
    assert await crud.get_furniture(item.id) is not None

    await case.cb(ADMIN_ID, AdminCB(action="delete_furniture").pack())
    category_button = next(
        b
        for b in case.inline_buttons()
        if (b.text or "").startswith("Кухонная мебель")
    )
    await case.cb(ADMIN_ID, category_button.callback_data)
    item_button = _buttons(case, "delete_item")[0]
    await case.cb(ADMIN_ID, item_button.callback_data)
    confirm = next(
        b for b in case.inline_buttons() if (b.text or "") == "✅ Удалить"
    )
    case.clear()
    await case.cb(ADMIN_ID, confirm.callback_data)
    assert any("Мебель удалена." in t for t in case.edited_texts())
    assert await crud.get_furniture(item.id) is None
    assert await crud.get_photos(item.id) == []

    case.clear()
    await case.cb(ADMIN_ID, confirm.callback_data)
    assert any("неактуальна" in (a.text or "") for a in case.answered())
