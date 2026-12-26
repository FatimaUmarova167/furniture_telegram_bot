import logging

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import selectinload

from database.models import Category, Furniture, FurniturePhoto, User
from database.session import Session


class CrudFurniture:
    # Пользователи
    async def register_user(
        self, telegram_id, username, firstname, lastname, is_admin=False
    ):
        async with Session() as session:
            user = await session.scalar(
                select(User).where(User.telegram_id == telegram_id)
            )
            if user is None:
                session.add(
                    User(
                        telegram_id=telegram_id,
                        username=username,
                        firstname=firstname,
                        lastname=lastname,
                        is_admin=is_admin,
                    )
                )
                try:
                    await session.commit()
                    return
                except IntegrityError:
                    await session.rollback()
                    user = await session.scalar(
                        select(User).where(User.telegram_id == telegram_id)
                    )
            if user is not None and is_admin and not user.is_admin:
                user.is_admin = True
                await session.commit()

    async def is_admin(self, telegram_id):
        async with Session() as session:
            result = await session.scalar(
                select(User.is_admin).where(User.telegram_id == telegram_id)
            )
            return bool(result)

    # Категории
    async def get_categories(self):
        async with Session() as session:
            result = await session.scalars(
                select(Category).order_by(Category.id)
            )
            return list(result)

    async def get_category(self, category_id):
        async with Session() as session:
            return await session.get(Category, category_id)

    async def add_category(self, name, category_type, description=None):
        # SQLite не умеет сравнивать русские буквы без учёта регистра
        for category in await self.get_categories():
            if category.name.casefold() == name.casefold():
                raise ValueError("Категория уже существует")
        try:
            async with Session() as session:
                category = Category(
                    name=name, type=category_type, description=description
                )
                session.add(category)
                await session.commit()
                return category
        except IntegrityError as error:
            raise ValueError("Категория уже существует") from error

    async def get_categories_with_furniture_count(self):
        async with Session() as session:
            result = await session.execute(
                select(Category, func.count(Furniture.id))
                .outerjoin(Furniture, Furniture.category_name == Category.name)
                .group_by(Category.id)
                .order_by(Category.id)
            )
            return [(category, count) for category, count in result.all()]

    # Мебель
    async def create_furniture(self, description, category, country):
        try:
            async with Session() as session:
                furniture = Furniture(
                    description=description,
                    category_name=category,
                    country_origin=country,
                )
                session.add(furniture)
                await session.commit()
                return furniture
        except SQLAlchemyError:
            logging.exception("Ошибка сохранения мебели")
            return None

    async def create_furniture_with_photos(
        self, description, category, country, photos
    ):
        try:
            async with Session() as session:
                furniture = Furniture(
                    description=description,
                    category_name=category,
                    country_origin=country,
                )
                session.add(furniture)
                await session.flush()
                session.add_all([
                    FurniturePhoto(furniture_id=furniture.id, file_id=file_id)
                    for file_id in photos
                ])
                await session.commit()
                return furniture
        except SQLAlchemyError:
            logging.exception("Ошибка сохранения мебели с фото")
            return None

    async def add_photos_to_furniture(self, furniture_id, photos):
        try:
            async with Session() as session:
                session.add_all([
                    FurniturePhoto(furniture_id=furniture_id, file_id=file_id)
                    for file_id in photos
                ])
                await session.commit()
                return True
        except SQLAlchemyError:
            logging.exception("Ошибка сохранения фото")
            return False

    async def get_furniture_list(
        self, category_id, country=None, kitchen_type=None
    ):
        category = await self.get_category(category_id)
        if category is None:
            return []
        query = select(Furniture).where(
            Furniture.category_name == category.name
        )
        if country:
            query = query.where(Furniture.country_origin == country)
        if kitchen_type:
            query = query.where(
                Furniture.description.startswith(f"[{kitchen_type}]")
            )
        async with Session() as session:
            result = await session.scalars(query.order_by(Furniture.id))
            return list(result)

    async def get_furniture(self, furniture_id):
        async with Session() as session:
            return await session.get(Furniture, furniture_id)

    async def get_photos(self, furniture_id):
        async with Session() as session:
            result = await session.scalars(
                select(FurniturePhoto.file_id)
                .where(FurniturePhoto.furniture_id == furniture_id)
                .order_by(FurniturePhoto.id)
            )
            return list(result)

    async def delete_furniture(self, furniture_id):
        try:
            async with Session() as session:
                furniture = await session.scalar(
                    select(Furniture)
                    .where(Furniture.id == furniture_id)
                    .options(selectinload(Furniture.photos))
                )
                if furniture is None:
                    return False
                await session.delete(furniture)
                await session.commit()
                return True
        except SQLAlchemyError:
            logging.exception("Ошибка удаления мебели")
            return False
