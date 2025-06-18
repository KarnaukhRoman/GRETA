from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db.base import Base
from core.db.base_token import BaseRefreshToken

from core.db.mixins import CrUpDtMixin, RTokenMixin
from core.db.mixins import IdIntPkMixin


class User(Base, IdIntPkMixin, CrUpDtMixin, RTokenMixin):
    email: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True)

    user_roles: Mapped[list["UserRole"]] = relationship(
        "UserRole",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="joined",
    )
    user_profile: Mapped["UserProfile"] = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    refresh_tokens: Mapped[list["UserRefreshToken"]] = relationship(
        "AdminRefreshToken", back_populates="admin", cascade="all, delete-orphan"
    )

    @property
    def roles(self):
        return [ur.role for ur in self.user_roles]

    @property
    def is_admin(self) -> bool:
        return any(role.name == "admin" for role in self.roles)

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
        """Автоматично проксує поля з user_profile"""
        if name in self.PROFILE_FIELDS:
            if self.user_profile:
                return getattr(self.user_profile, name, "")
            return ""
        raise AttributeError(
            f"'{self.__class__.__name__}' object has no attribute '{name}'"
        )

    @property
    def full_name(self) -> str:
        """Повертає повне ім'я користувача"""
        if self.user_profile:
            return f"{self.first_name} {self.last_name}"  # Тепер використовуємо проксовані поля
        return ""


class Role(IdIntPkMixin, Base):
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    user_roles: Mapped[list["UserRole"]] = relationship(
        "UserRole", back_populates="role", lazy="joined"
    )


class UserRole(Base, CrUpDtMixin):

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), primary_key=True)
    # created_at: Mapped[datetime] = mapped_column('created_at', DateTime, default=func.now(), nullable=True)
    # note: Mapped[str | None] = mapped_column(String, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="user_roles")
    role: Mapped["Role"] = relationship("Role", back_populates="user_roles")


class UserProfile(Base, IdIntPkMixin, CrUpDtMixin):
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))
    phone_number: Mapped[str] = mapped_column(String(20), nullable=True)
    user = relationship("User", back_populates="user_profile")


class UserRefreshToken(BaseRefreshToken):

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    user: Mapped["User"] = relationship("User", back_populates="refresh_tokens")
