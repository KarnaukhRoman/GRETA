from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db.base import Base
from core.db.base_token import BaseRefreshToken

from core.db.mixins import CrUpDtMixin, RTokenMixin
from core.db.mixins import IdIntPkMixin


class Student(Base, IdIntPkMixin, CrUpDtMixin, RTokenMixin):
    """
    Модель студента системы.
    
    Представляет студента с персональными данными и контактной информацией.
    Поддерживает связь с refresh токенами для управления сессиями.
    
    Attributes:
        first_name: Имя студента
        last_name: Фамилия студента
        email: Email адрес (уникальный)
        password: Хешированный пароль
        phone_number: Номер телефона
        is_active: Флаг активности аккаунта
        refresh_tokens: Связь с refresh токенами
    """
    
    first_name: Mapped[str] = mapped_column(
        String(45), nullable=False,
        comment="Student's first name"
    )
    last_name: Mapped[str] = mapped_column(
        String(45), nullable=False,
        comment="Student's last name"
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True,
        comment="Student's email address (unique)"
    )
    password: Mapped[str] = mapped_column(
        String(255), nullable=False,
        comment="Student's hashed password"
    )
    phone_number: Mapped[str] = mapped_column(
        String(20), nullable=True,
        comment="Student's phone number"
    )
    is_active: Mapped[bool] = mapped_column(
        default=True,
        comment="Account activity flag"
    )
    
    # Связь с refresh токенами
    refresh_tokens: Mapped[list["StudentRefreshToken"]] = relationship(
        "StudentRefreshToken", 
        back_populates="student", 
        cascade="all, delete-orphan",
        comment="Student's refresh tokens"
    )

    student_profile: Mapped["StudentProfile"] = relationship(
        "StudentProfile",
        back_populates="student",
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
        """Автоматично проксує поля з student_profile"""
        if name in self.PROFILE_FIELDS:
            if self.student_profile:
                return getattr(self.student_profile, name, "")
            return ""
        raise AttributeError(
            f"'{self.__class__.__name__}' object has no attribute '{name}'"
        )

    @property
    def full_name(self) -> str:
        """Повертає повне ім'я студента"""
        if self.student_profile:
            return f"{self.first_name} {self.last_name}"  # Тепер використовуємо проксовані поля
        return ""


class StudentProfile(Base, IdIntPkMixin, CrUpDtMixin):
    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))
    phone_number: Mapped[str] = mapped_column(String(20), nullable=True)
    student = relationship("Student", back_populates="student_profile")


class StudentRefreshToken(BaseRefreshToken):
    """
    Модель refresh токена для студентов.
    
    Наследует базовую модель BaseRefreshToken и добавляет
    связь с конкретным студентом через student_id.
    
    Attributes:
        student_id: ID студента (внешний ключ)
        student: Связь с моделью Student
    """

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"), 
        nullable=False, 
        index=True,
        comment="Student ID (foreign key)"
    )

    # Связь со студентом
    student: Mapped["Student"] = relationship(
        "Student", 
        back_populates="refresh_tokens",
        comment="Relationship with student model"
    )
