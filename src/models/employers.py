from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db.base import Base
from core.db.base_token import BaseRefreshToken

from core.db.mixins import CrUpDtMixin, RTokenMixin
from core.db.mixins import IdIntPkMixin


class Employer(Base, IdIntPkMixin, CrUpDtMixin):
    email: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True)

    profile: Mapped["EmployerProfile"] = relationship(
        "EmployerProfile",
        back_populates="employer",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    refresh_tokens: Mapped[list["EmployerRefreshToken"]] = relationship(
        "EmployerRefreshToken", back_populates="employer", cascade="all, delete-orphan"
    )

    # Список полів, які треба проксувати з профілю
    # Просто додайте сюди нові поля, і вони автоматично стануть доступними
    PROFILE_FIELDS = [
        "first_name",
        "last_name",
        "phone_number",
        "company_name",
        # "birth_date",
        # "address",
        # "city",
        # "postal_code",
    ]

    def __getattr__(self, name):
        """Автоматично проксує поля з profile"""
        if name in self.PROFILE_FIELDS:
            if self.profile:
                return getattr(self.profile, name, "")
            return ""
        raise AttributeError(
            f"'{self.__class__.__name__}' object has no attribute '{name}'"
        )

    @property
    def full_name(self) -> str:
        """Повертає повне ім'я работодателя"""
        if self.profile:
            return f"{self.first_name} {self.last_name}"  # Тепер використовуємо проксовані поля
        return ""


class EmployerProfile(Base, IdIntPkMixin, CrUpDtMixin):
    employer_id: Mapped[int] = mapped_column(
        ForeignKey("employers.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))
    phone_number: Mapped[str] = mapped_column(String(20), nullable=True)
    company_name: Mapped[str] = mapped_column(String(50))
    position: Mapped[str] = mapped_column(String(50))
    employer = relationship("Employer", back_populates="profile")


class EmployerRefreshToken(BaseRefreshToken):

    employer_id: Mapped[int] = mapped_column(
        ForeignKey("employers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    employer: Mapped["Employer"] = relationship(
        "Employer", back_populates="refresh_tokens"
    )
