from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db.base import Base
from core.db.base_token import BaseRefreshToken
from core.db.mixins.create_update_dt import CrUpDtMixin
from core.db.mixins.id_int_pk import IdIntPkMixin


class Employer(Base, IdIntPkMixin, CrUpDtMixin):
    """
    Модель работодателя системы.
    
    Представляет работодателя с информацией о компании и контактными данными.
    Поддерживает связь с refresh токенами для управления сессиями.
    
    Attributes:
        first_name: Имя работодателя
        last_name: Фамилия работодателя
        email: Email адрес (уникальный)
        password: Хешированный пароль
        phone_number: Номер телефона
        company_name: Название компании
        is_active: Флаг активности аккаунта
        refresh_tokens: Связь с refresh токенами
    """
    
    first_name: Mapped[str] = mapped_column(
        String(45), nullable=False,
        comment="Employer's first name"
    )
    last_name: Mapped[str] = mapped_column(
        String(45), nullable=False,
        comment="Employer's last name"
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True,
        comment="Employer's email address (unique)"
    )
    password: Mapped[str] = mapped_column(
        String(255), nullable=False,
        comment="Employer's hashed password"
    )
    phone_number: Mapped[str] = mapped_column(
        String(20), nullable=True,
        comment="Employer's phone number"
    )
    company_name: Mapped[str] = mapped_column(
        String(255), nullable=True,
        comment="Employer's company name"
    )
    is_active: Mapped[bool] = mapped_column(
        default=True,
        comment="Account activity flag"
    )
    
    # Связь с refresh токенами
    refresh_tokens: Mapped[list["EmployerRefreshToken"]] = relationship(
        "EmployerRefreshToken", 
        back_populates="employer", 
        cascade="all, delete-orphan",
        comment="Employer's refresh tokens"
    )

    employer_profile: Mapped["EmployerProfile"] = relationship(
        "EmployerProfile",
        back_populates="employer",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # Список полів, які треба проксувати з профілю
    # Просто додайте сюди нові поля, і вони автоматично стануть доступними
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
        """Автоматично проксує поля з employer_profile"""
        if name in self.PROFILE_FIELDS:
            if self.employer_profile:
                return getattr(self.employer_profile, name, "")
            return ""
        raise AttributeError(
            f"'{self.__class__.__name__}' object has no attribute '{name}'"
        )

    @property
    def full_name(self) -> str:
        """Повертає повне ім'я работодателя"""
        if self.employer_profile:
            return f"{self.first_name} {self.last_name}"  # Тепер використовуємо проксовані поля
        return ""


class EmployerProfile(Base, IdIntPkMixin, CrUpDtMixin):
    employer_id: Mapped[int] = mapped_column(
        ForeignKey("employers.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))
    phone_number: Mapped[str] = mapped_column(String(20), nullable=True)
    employer = relationship("Employer", back_populates="employer_profile")


class EmployerRefreshToken(BaseRefreshToken):
    """
    Модель refresh токена для работодателей.
    
    Наследует базовую модель BaseRefreshToken и добавляет
    связь с конкретным работодателем через employer_id.
    
    Attributes:
        employer_id: ID работодателя (внешний ключ)
        employer: Связь с моделью Employer
    """

    employer_id: Mapped[int] = mapped_column(
        ForeignKey("employers.id", ondelete="CASCADE"), 
        nullable=False, 
        index=True,
        comment="Employer ID (foreign key)"
    )

    # Связь с работодателем
    employer: Mapped["Employer"] = relationship(
        "Employer", 
        back_populates="refresh_tokens",
        comment="Relationship with employer model"
    )
