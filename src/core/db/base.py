from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.declarative import declarative_base

from sqlalchemy.orm import declared_attr

from core.config import settings
from utils import camel_case_to_snake_case

# Создаем базовый класс для всех моделей SQLAlchemy
# Этот класс предоставляет базовую функциональность для всех моделей в приложении
Base = declarative_base()

class Base(DeclarativeBase):
    __abstract__ = True

    metadata = MetaData(
        naming_convention=settings.db.naming_convention
    )

    @declared_attr.directive
    def __tablename__(cls) -> str:
        return f"{camel_case_to_snake_case(cls.__name__)}s"
