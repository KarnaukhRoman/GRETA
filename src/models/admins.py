from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db.base import Base
from core.db.base_token import BaseRefreshToken
from core.db.mixins.create_update_dt import CrUpDtMixin
from core.db.mixins.id_int_pk import IdIntPkMixin
from core.db.mixins import RTokenMixin


class Admin(Base, IdIntPkMixin, CrUpDtMixin):
    """
    Модель администратора системы.
    
    Представляет администратора с базовыми полями для аутентификации
    и управления. Поддерживает супер-администраторов и обычных администраторов.
    Имеет связь с refresh токенами для управления сессиями.
    
    Attributes:
        first_name: Имя администратора
        last_name: Фамилия администратора
        email: Email адрес (уникальный)
        password: Хешированный пароль
        is_super_admin: Флаг супер-администратора
        is_active: Флаг активности аккаунта
        refresh_tokens: Связь с refresh токенами
    """
    
    first_name: Mapped[str] = mapped_column(
        String(45), nullable=False,
        comment="Administrator's first name"
    )
    last_name: Mapped[str] = mapped_column(
        String(45), nullable=False,
        comment="Administrator's last name"
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True,
        comment="Administrator's email address (unique)"
    )
    password: Mapped[str] = mapped_column(
        String(255), nullable=False,
        comment="Administrator's hashed password"
    )
    is_super_admin: Mapped[bool] = mapped_column(
        Boolean, nullable=True, default=False,
        comment="Super administrator flag (1 - super-admin, 0 - admin)"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True,
        comment="Account activity flag (1 - enable, 0 - disable)"
    )
    
    # Связь с refresh токенами
    refresh_tokens: Mapped[list["AdminRefreshToken"]] = relationship(
        "AdminRefreshToken", 
        back_populates="admin", 
        cascade="all, delete-orphan",
        comment="Administrator's refresh tokens"
    )


class AdminRefreshToken(BaseRefreshToken):
    """
    Модель refresh токена для администраторов.
    
    Наследует базовую модель BaseRefreshToken и добавляет
    связь с конкретным администратором через admin_id.
    
    Attributes:
        admin_id: ID администратора (внешний ключ)
        admin: Связь с моделью Admin
    """

    admin_id: Mapped[int] = mapped_column(
        ForeignKey("admins.id", ondelete="CASCADE"), 
        nullable=False, 
        index=True,
        comment="Administrator ID (foreign key)"
    )

    # Связь с администратором
    admin: Mapped["Admin"] = relationship(
        "Admin", 
        back_populates="refresh_tokens",
        comment="Relationship with administrator model"
    )
