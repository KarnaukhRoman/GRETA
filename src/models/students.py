from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db.base import Base
from core.db.base_token import BaseRefreshToken

from core.db.mixins import CrUpDtMixin, RTokenMixin
from core.db.mixins import IdIntPkMixin


class Student(Base, IdIntPkMixin, CrUpDtMixin, RTokenMixin):
    email: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True)

    student_profile: Mapped["StudentProfile"] = relationship(
        "StudentProfile",
        back_populates="student",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    refresh_tokens: Mapped[list["StudentRefreshToken"]] = relationship(
        "StudentRefreshToken", back_populates="student", cascade="all, delete-orphan"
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

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student: Mapped["Student"] = relationship(
        "Student", back_populates="refresh_tokens"
    )
