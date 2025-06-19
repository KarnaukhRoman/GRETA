from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db.base import Base
from core.db.base_token import BaseRefreshToken

from core.db.mixins import CrUpDtMixin, RTokenMixin
from core.db.mixins import IdIntPkMixin


class User(Base, IdIntPkMixin, CrUpDtMixin, RTokenMixin):
    """
    Модель пользователя системы.
    
    Представляет пользователя с ролевой системой и профилем.
    Поддерживает множественные роли через связь many-to-many.
    Имеет автоматическое проксирование полей из профиля.
    
    Attributes:
        email: Email адрес пользователя
        password: Хешированный пароль
        is_active: Флаг активности аккаунта
        user_roles: Связь с ролями пользователя
        user_profile: Связь с профилем пользователя
        refresh_tokens: Связь с refresh токенами
    """
    
    email: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False,
        comment="User's email address (unique)"
    )
    password: Mapped[str] = mapped_column(
        String(255), nullable=False,
        comment="User's hashed password"
    )
    is_active: Mapped[bool] = mapped_column(
        default=True,
        comment="Account activity flag"
    )

    # Связи с другими моделями
    user_roles: Mapped[list["UserRole"]] = relationship(
        "UserRole",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="joined",
        comment="User's roles"
    )
    user_profile: Mapped["UserProfile"] = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
        comment="User's profile"
    )

    refresh_tokens: Mapped[list["UserRefreshToken"]] = relationship(
        "UserRefreshToken", 
        back_populates="user", 
        cascade="all, delete-orphan",
        comment="User's refresh tokens"
    )

    @property
    def roles(self):
        """
        Получает список ролей пользователя.
        
        Извлекает роли из связи user_roles и возвращает
        список объектов Role.
        
        Returns:
            list: Список ролей пользователя
        """
        return [ur.role for ur in self.user_roles]

    @property
    def is_admin(self) -> bool:
        """
        Проверяет, является ли пользователь администратором.
        
        Ищет роль "admin" в списке ролей пользователя.
        
        Returns:
            bool: True если пользователь имеет роль admin
        """
        return any(role.name == "admin" for role in self.roles)

    # Список полей, которые проксируются из профиля
    PROFILE_FIELDS = [
        "first_name",
        "last_name",
        "phone_number",
        # "birth_date",
        # "address",
        # "city",
        # "postal_code",
    ]

    def __getattr__(self, name):
        """
        Автоматически проксирует поля из user_profile.
        
        Позволяет обращаться к полям профиля напрямую через объект User.
        Например: user.first_name вместо user.user_profile.first_name
        
        Args:
            name: Имя атрибута для получения
            
        Returns:
            Any: Значение поля из профиля или пустая строка
            
        Raises:
            AttributeError: Если атрибут не найден в профиле
        """
        if name in self.PROFILE_FIELDS:
            if self.user_profile:
                return getattr(self.user_profile, name, "")
            return ""
        raise AttributeError(
            f"'{self.__class__.__name__}' object has no attribute '{name}'"
        )

    @property
    def full_name(self) -> str:
        """
        Возвращает полное имя пользователя.
        
        Объединяет first_name и last_name из профиля.
        
        Returns:
            str: Полное имя пользователя или пустая строка
        """
        if self.user_profile:
            return f"{self.first_name} {self.last_name}"  # Используем проксированные поля
        return ""


class Role(IdIntPkMixin, Base):
    """
    Модель роли в системе.
    
    Представляет роль, которую может иметь пользователь.
    Поддерживает связь many-to-many с пользователями.
    
    Attributes:
        name: Название роли (уникальное)
        user_roles: Связь с пользователями, имеющими эту роль
    """
    
    name: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False,
        comment="Role name (unique)"
    )

    user_roles: Mapped[list["UserRole"]] = relationship(
        "UserRole", 
        back_populates="role", 
        lazy="joined",
        comment="Users with this role"
    )


class UserRole(Base, CrUpDtMixin):
    """
    Промежуточная модель для связи many-to-many между User и Role.
    
    Реализует связь пользователей с ролями через составной первичный ключ.
    
    Attributes:
        user_id: ID пользователя (часть первичного ключа)
        role_id: ID роли (часть первичного ключа)
        user: Связь с пользователем
        role: Связь с ролью
    """

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), 
        primary_key=True,
        comment="User ID (part of primary key)"
    )
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id"), 
        primary_key=True,
        comment="Role ID (part of primary key)"
    )

    user: Mapped["User"] = relationship(
        "User", 
        back_populates="user_roles",
        comment="Relationship with user"
    )
    role: Mapped["Role"] = relationship(
        "Role", 
        back_populates="user_roles",
        comment="Relationship with role"
    )


class UserProfile(Base, IdIntPkMixin, CrUpDtMixin):
    """
    Модель профиля пользователя.
    
    Содержит дополнительную информацию о пользователе:
    имя, фамилию, телефон и другие персональные данные.
    
    Attributes:
        user_id: ID пользователя (внешний ключ)
        first_name: Имя пользователя
        last_name: Фамилия пользователя
        phone_number: Номер телефона
        user: Связь с пользователем
    """
    
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), 
        unique=True, 
        nullable=False,
        comment="User ID (foreign key)"
    )
    first_name: Mapped[str] = mapped_column(
        String(50),
        comment="User's first name"
    )
    last_name: Mapped[str] = mapped_column(
        String(50),
        comment="User's last name"
    )
    phone_number: Mapped[str] = mapped_column(
        String(20), nullable=True,
        comment="User's phone number"
    )
    
    user = relationship(
        "User", 
        back_populates="user_profile",
        comment="Relationship with user"
    )


class UserRefreshToken(BaseRefreshToken):
    """
    Модель refresh токена для пользователей.
    
    Наследует базовую модель BaseRefreshToken и добавляет
    связь с конкретным пользователем через user_id.
    
    Attributes:
        user_id: ID пользователя (внешний ключ)
        user: Связь с моделью User
    """

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False, 
        index=True,
        comment="User ID (foreign key)"
    )

    user: Mapped["User"] = relationship(
        "User", 
        back_populates="refresh_tokens",
        comment="Relationship with user model"
    )
