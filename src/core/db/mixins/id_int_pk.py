from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column


class IdIntPkMixin:
    """
    Миксин для добавления целочисленного первичного ключа.
    
    Предоставляет стандартное поле id типа Integer с автоинкрементом
    и первичным ключом для всех моделей, которые его используют.
    
    Attributes:
        id: Целочисленный первичный ключ с автоинкрементом
    """
    
    id: Mapped[int] = mapped_column(
        Integer, 
        primary_key=True, 
        autoincrement=True,
        comment="Unique record identifier"
    )