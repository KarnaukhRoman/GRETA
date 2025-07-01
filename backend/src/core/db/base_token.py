from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import String, DateTime, Boolean, Text, TIMESTAMP, func
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base
from core.db.mixins import IdIntPkMixin


class BaseRefreshToken(Base, IdIntPkMixin):
    """
    Базовая модель для всех refresh токенов.
    
    Абстрактная модель, которая содержит общие поля и методы
    для всех типов refresh токенов (Admin, User, Student, Employer).
    Обеспечивает безопасность, отслеживание использования и управление жизненным циклом токенов.
    
    Attributes:
        token_hash: Хеш токена для безопасного хранения
        created_at: Время создания токена
        expires_at: Время истечения токена
        last_used_at: Время последнего использования
        is_revoked: Флаг отзыва токена
        revoked_at: Время отзыва токена
        revoked_reason: Причина отзыва токена
        device_info: Информация об устройстве (JSON)
    """
    __abstract__ = True
    
    token_hash: Mapped[str] = mapped_column(
        String(512), unique=True, nullable=False, index=True,
        comment="Token hash for secure storage in database"
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now(),
        comment="Token creation timestamp"
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, index=True,
        comment="Token expiration timestamp"
    )
    last_used_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True,
        comment="Token last usage timestamp"
    )
    is_revoked: Mapped[bool] = mapped_column(
        Boolean, default=False,
        comment="Token revocation flag"
    )
    revoked_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True,
        comment="Token revocation timestamp"
    )
    revoked_reason: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True,
        comment="Token revocation reason"
    )
    device_info: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True,
        comment="Device information in JSON format"
    )

    def is_valid(self) -> bool:
        """
        Проверяет валидность токена.
        
        Токен считается валидным, если:
        1. Он не отозван (is_revoked = False)
        2. Не истек (expires_at > текущее время)
        
        Returns:
            bool: True если токен валиден, False если нет
        """
        now = datetime.now(timezone.utc)
        # Приводим expires_at к UTC если он naive
        expires_utc = self.expires_at.replace(tzinfo=timezone.utc) if self.expires_at.tzinfo is None else self.expires_at
        return not self.is_revoked and expires_utc > now

    def revoke(self, reason: str = "manual"):
        """
        Отзывает токен.
        
        Устанавливает флаг отзыва, время отзыва и причину.
        Отозванный токен больше не может быть использован.
        
        Args:
            reason: Причина отзыва токена (по умолчанию "manual")
        """
        self.is_revoked = True
        self.revoked_at = datetime.now(timezone.utc)
        self.revoked_reason = reason
