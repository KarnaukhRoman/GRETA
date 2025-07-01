from datetime import datetime
from sqlalchemy import DateTime, String, Boolean
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column


class RTokenMixin:
    """
    Миксин для добавления полей refresh токена.
    
    Предоставляет базовые поля для работы с refresh токенами:
    - refresh_token: сам токен
    - is_active: флаг активности токена
    
    Attributes:
        refresh_token: Refresh токен для аутентификации
        is_active: Флаг активности токена
    """
    
    refresh_token: Mapped[str] = mapped_column(
        String(255), 
        nullable=True,
        comment="Refresh token for authentication"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, 
        default=True,
        comment="Token activity flag"
    )
    token_expires_at: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=True,
        comment="Token expiration timestamp"
    )