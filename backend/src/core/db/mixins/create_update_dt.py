from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column


class CrUpDtMixin:
    """
    Миксин для добавления полей времени создания и обновления записи.
    
    Автоматически управляет временными метками создания и последнего обновления
    для всех моделей, которые его используют. Поле updated_at обновляется
    автоматически при каждом изменении записи.
    
    Attributes:
        created_at: Время создания записи (устанавливается автоматически)
        updated_at: Время последнего обновления записи (обновляется автоматически)
    """
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=func.now(), 
        nullable=False,
        comment="Record creation timestamp"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=func.now(), 
        onupdate=func.now(), 
        nullable=False,
        comment="Record last update timestamp"
    )
