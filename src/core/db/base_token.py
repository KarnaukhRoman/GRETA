from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import String, DateTime, Boolean, Text, TIMESTAMP, func
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base
from core.db.mixins import IdIntPkMixin


class BaseRefreshToken(Base, IdIntPkMixin):
    """Базовий клас для всіх моделей refresh токенів"""
    __abstract__ = True
    token_hash: Mapped[str] = mapped_column(
        String(512), unique=True, nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    last_used_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_revoked: Mapped[bool] = mapped_column(Boolean, default=False)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    revoked_reason: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    device_info: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    def is_valid(self) -> bool:
        """Перевіряє чи токен валідний"""
        now = datetime.now(timezone.utc)
        # Приводим expires_at к UTC если он naive
        expires_utc = self.expires_at.replace(tzinfo=timezone.utc) if self.expires_at.tzinfo is None else self.expires_at
        return not self.is_revoked and expires_utc > now

    def revoke(self, reason: str = "manual"):
        """Відкликає токен"""
        self.is_revoked = True
        self.revoked_at = datetime.now(timezone.utc)
        self.revoked_reason = reason
