import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    """Общий Base проекта. Все импортируют: from database.models import Base."""
    pass


def _uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=_uuid)
    telegram_id = Column(BigInteger, unique=True, nullable=False)
    username = Column(String(255), nullable=True)
    firstname = Column(String(255), nullable=True)
    lastname = Column(String(255), nullable=True)
    registration_date = Column(DateTime, default=datetime.now)
    is_admin = Column(Boolean, default=False, nullable=False)


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    type = Column(String(20), nullable=False, default="none")  # "country" | "kitchen" | "none"
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now)


class Furniture(Base):
    __tablename__ = "furnitures"

    id = Column(Integer, primary_key=True, autoincrement=True)
    description = Column(Text, nullable=False)
    category_name = Column(String(255), ForeignKey("categories.name"), nullable=False)
    country_origin = Column(String(2), nullable=False)  # "RU" / "TR"
    created_at = Column(DateTime, default=datetime.now)

    photos = relationship(
        "FurniturePhoto",
        back_populates="furniture",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class FurniturePhoto(Base):
    __tablename__ = "furniture_photos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    furniture_id = Column(
        Integer, ForeignKey("furnitures.id", ondelete="CASCADE"), nullable=False
    )
    file_id = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.now)

    furniture = relationship("Furniture", back_populates="photos")
