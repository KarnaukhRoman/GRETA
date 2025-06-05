from datetime import datetime
from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column


class RTokenMixin:
    refresh_token: Mapped[str] = mapped_column(String(512), nullable=False, comment="Refresh Token")
    token_expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)