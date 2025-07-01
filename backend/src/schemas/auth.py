from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# 🔐 Для логіну
class LoginСredentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    # grant_type: str = Field(default="password") -#f or future projects with OAuth2


class TokenModel(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# ✅ Відповідь при оновлені access токену через refresh
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# 🔄 Схема для refresh токена
class RefreshTokenRequest(BaseModel):
    refresh_token: str
    grant_type: str = "refresh_token"


# 📊 Схема для статистики токенов
class TokenStats(BaseModel):
    total: int
    active: int
    expired: int
    revoked: int
    table_name: str


# 🚪 Схема для logout
class LogoutRequest(BaseModel):
    refresh_token: Optional[str] = None
    revoke_all: bool = False


# 📱 Схема для информации об устройстве
class DeviceInfo(BaseModel):
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    device_type: Optional[str] = None


# 👤 Базовая схема для данных пользователя из токена
class BaseUserDataFromToken(BaseModel):
    """
    Базовая схема для данных пользователя из JWT токена.
    
    Содержит общие поля для всех типов пользователей.
    Используется как основа для специфичных схем.
    
    Attributes:
        sub: ID пользователя
        email: Email пользователя
        user_type: Тип пользователя ("admin", "student", "employer", "user")
        exp: Время истечения токена
        iat: Время создания токена
    """
    sub: int  # user_id
    email: EmailStr
    user_type: str  # "admin", "student", "employer", "user"
    exp: datetime
    iat: datetime
