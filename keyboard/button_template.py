from keyboard.callbacks import AdminCB, MenuCB, CategoryTypeCB
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)


CATEGORY_TYPES = {
    "country": "По стране производства",
    "kitchen": "По типу кухни",
    "none": "Сразу список товаров",
}


def make_row_inline_keyboards(buttons):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=text, callback_data=data)]
        for text, data in buttons
    ])


def admin_action(action):
    return AdminCB(
        action=action,
        category_id=0,
        furniture_id=0
    ).pack()


admin_kb = make_row_inline_keyboards([
    ("➕ Добавить категорию", admin_action("add_category")),
    ("📝 Добавить мебель", admin_action("add_furniture")),
    ("🗑 Удалить мебель", admin_action("delete_furniture")),
    ("⬅️ Назад", MenuCB(action="main").pack()),
])


CANCEL_TEXT = "Отменить"


category_cancel_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=CANCEL_TEXT)]
    ],
    resize_keyboard=True,
    one_time_keyboard=False,
)


def category_kb(step):
    buttons = []

    if step == "type":
        buttons = [
            (label, CategoryTypeCB(category_type=key).pack())
            for key, label in CATEGORY_TYPES.items()
        ]

    elif step == "description":
        buttons = [
            ("Пропустить", "category_skip")
        ]

    buttons.append(("Назад", f"category_back:{step}"))

    return make_row_inline_keyboards(buttons)