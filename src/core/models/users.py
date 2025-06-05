from sqlalchemy import Column, Integer, String, Boolean, Table, Date, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

from datetime import datetime

from .mixins.create_update_dt import CrUpDtMixin
from .mixins.id_int_pk import IdIntPkMixin


class User(IdIntPkMixin, CrUpDtMixin, Base):
    email: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    # created_at: Mapped[datetime] = mapped_column('created_at', DateTime, default=func.now())
    # updated_at: Mapped[datetime] = mapped_column('updated_at', DateTime, default=func.now(), onupdate=func.now())
    is_active: Mapped[bool] = mapped_column(default=True)

    user_roles: Mapped[list["UserRole"]] = relationship("UserRole", back_populates="user", lazy="joined")

    @property
    def roles(self):
        return [ur.role for ur in self.user_roles]

    @property
    def is_admin(self) -> bool:
        return any(role.name == "admin" for role in self.roles)


class Role(IdIntPkMixin, Base):
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    user_roles: Mapped[list["UserRole"]] = relationship("UserRole", back_populates="role", lazy="joined")

class UserRole(IdIntPkMixin, CrUpDtMixin, Base):

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), primary_key=True)
    # created_at: Mapped[datetime] = mapped_column('created_at', DateTime, default=func.now(), nullable=True)
    # note: Mapped[str | None] = mapped_column(String, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="user_roles")
    role: Mapped["Role"] = relationship("Role", back_populates="user_roles")