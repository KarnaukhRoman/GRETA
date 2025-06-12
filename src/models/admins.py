from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from core.db.base import Base
from core.db.mixins.create_update_dt import CrUpDtMixin
from core.db.mixins.id_int_pk import IdIntPkMixin
from core.db.mixins import RTokenMixin


class Admin(Base, IdIntPkMixin, CrUpDtMixin, RTokenMixin):
    first_name: Mapped[str] = mapped_column(String(45), nullable=False)
    last_name: Mapped[str] = mapped_column(String(45), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_super_admin: Mapped[bool] = mapped_column(
        Boolean, nullable=True, default=False, comment="1 - super-admin, 0 - admin"
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="1 - enable, 0 - disable")