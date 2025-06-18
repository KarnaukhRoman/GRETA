from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db.base import Base
from core.db.base_token import BaseRefreshToken
from core.db.mixins.create_update_dt import CrUpDtMixin
from core.db.mixins.id_int_pk import IdIntPkMixin
from core.db.mixins import RTokenMixin


class Admin(Base, IdIntPkMixin, CrUpDtMixin):
    first_name: Mapped[str] = mapped_column(String(45), nullable=False)
    last_name: Mapped[str] = mapped_column(String(45), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_super_admin: Mapped[bool] = mapped_column(
        Boolean, nullable=True, default=False, comment="1 - super-admin, 0 - admin"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, comment="1 - enable, 0 - disable"
    )
    refresh_tokens: Mapped[list["AdminRefreshToken"]] = relationship(
        "AdminRefreshToken", back_populates="admin", cascade="all, delete-orphan"
    )


class AdminRefreshToken(BaseRefreshToken):

    admin_id: Mapped[int] = mapped_column(
        ForeignKey("admins.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Використовуємо строкове посилання - SQLAlchemy знайде модель автоматично
    admin: Mapped["Admin"] = relationship("Admin", back_populates="refresh_tokens")
