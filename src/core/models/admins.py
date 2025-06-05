from sqlalchemy import String, Boolean, Table, Date, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base
from .mixins.create_update_dt import CrUpDtMixin
from .mixins.id_int_pk import IdIntPkMixin
from .mixins.refersh_token import RTokenMixin


class Admin(Base, IdIntPkMixin, CrUpDtMixin, RTokenMixin):
    first_name: Mapped[str] = mapped_column(String(45), nullable=False)
    last_name: Mapped[str] = mapped_column(String(45), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_super_admin: Mapped[bool] = mapped_column(
        Boolean, nullable=True, default=False, comment="1 - super-admin, 0 - admin"
    )