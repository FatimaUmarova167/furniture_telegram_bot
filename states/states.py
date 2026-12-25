from aiogram.fsm.state import State, StatesGroup


class NewCategoryStates(StatesGroup):
    name_category = State()
    type_category = State()
    description_category = State()


class NewFurnitureStates(StatesGroup):
    category = State()
    kitchen_type = State()
    country = State()
    description = State()
    photos = State()


class RemoveFurnitureStates(StatesGroup):
    select_category = State()
    select_furniture = State()
    confirm = State()
