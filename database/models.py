import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Общий Base проекта. Все импортируют: from database.models import Base."""


def _uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_uuid
    )
    telegram_id: Mapped[int] = mapped_column(
        BigInteger, unique=True, nullable=False
    )
    username: Mapped[str | None] = mapped_column(String(255), nullable=True)
    firstname: Mapped[str | None] = mapped_column(String(255), nullable=True)
    lastname: Mapped[str | None] = mapped_column(String(255), nullable=True)
    registration_date: Mapped[datetime | None] = mapped_column(
        DateTime, default=datetime.now
    )
    is_admin: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    type: Mapped[str] = mapped_column(
        String(20), nullable=False, default="none"
    )  # "country" | "kitchen" | "none"
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, default=datetime.now
    )


class Furniture(Base):
    __tablename__ = "furniture"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category_name: Mapped[str] = mapped_column(
        String(255), ForeignKey("categories.name"), nullable=False
    )
    country_origin: Mapped[str] = mapped_column(
        String(2), nullable=False
    )  # "RU" / "TR"
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, default=datetime.now
    )

    photos: Mapped[list["FurniturePhoto"]] = relationship(
        "FurniturePhoto",
        back_populates="furniture",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class FurniturePhoto(Base):
    __tablename__ = "furniture_photos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    furniture_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("furniture.id", ondelete="CASCADE"),
        nullable=False,
    )
    file_id: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, default=datetime.now
    )

    furniture: Mapped["Furniture"] = relationship(
        "Furniture", back_populates="photos"
    )
