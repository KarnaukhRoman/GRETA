# LoginRequest, TokenResponse
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# 🔐 Для логіну
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=10)


# 🧾 JWT токен зі вбудованим user_id
class TokenData(BaseModel):
    user_id: int
    email: EmailStr
    roles: list[str] = []  # або list[RoleEnum] якщо використовуєш енум ролей


# 👤 Для відповіді поточного користувача
class CurrentUser(BaseModel):
    id: int
    email: EmailStr
    roles: list[str]

    class Config:
        from_attributes = True


# 🔄 Опціонально — для оновлення пароля
class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6, max_length=10)


class TokenInfo(BaseModel):
    token: str


class UserDataFromToken(BaseModel):
    id: str = Field(..., alias="sub")
    email: str
    is_super_admin: bool
    type: str

    class Config:
        extra = "ignore"  # ігноруємо зайві поля
        validate_by_name = True  # дозволяє використовувати 'id' при створенні об'єкта


class TokenBase(BaseModel):
    """
    Базовая схема токена.
    
    Содержит общие поля для всех операций с токенами.
    Используется как основа для других схем токенов.
    
    Attributes:
        token: Сам токен
        expires_at: Время истечения токена
        is_active: Флаг активности токена
        device_info: Информация об устройстве
        ip_address: IP адрес устройства
        user_agent: User-Agent браузера
    """
    
    token: str
    expires_at: datetime
    is_active: bool = True
    device_info: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class TokenCreate(BaseModel):
    """
    Схема для создания нового токена.
    
    Содержит поля, необходимые для создания токена.
    
    Attributes:
        user_id: ID пользователя (администратора, студента, работодателя)
        device_info: Информация об устройстве (опционально)
        ip_address: IP адрес устройства (опционально)
        user_agent: User-Agent браузера (опционально)
    """
    
    user_id: int
    device_info: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class TokenResponse(TokenBase):
    """
    Схема ответа с данными токена.
    
    Наследует TokenBase и добавляет поля id и временные метки.
    
    Attributes:
        id: Уникальный идентификатор токена
        created_at: Время создания токена
        updated_at: Время последнего обновления
    """
    
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        """
        Конфигурация Pydantic.
        
        Позволяет создавать объекты из ORM моделей.
        """
        from_attributes = True


class TokenStats(BaseModel):
    """
    Схема статистики токенов.
    
    Содержит статистическую информацию о токенах пользователя.
    
    Attributes:
        total_tokens: Общее количество токенов
        active_tokens: Количество активных токенов
        expired_tokens: Количество истекших токенов
        last_login: Время последнего входа
    """
    
    total_tokens: int
    active_tokens: int
    expired_tokens: int
    last_login: Optional[datetime] = None


class RefreshTokenRequest(BaseModel):
    """
    Схема запроса на обновление токена.
    
    Содержит refresh токен для получения нового access токена.
    
    Attributes:
        refresh_token: Refresh токен для обновления
    """
    
    refresh_token: str


class LogoutRequest(BaseModel):
    """
    Схема запроса на выход из системы.
    
    Содержит refresh токен для его деактивации.
    
    Attributes:
        refresh_token: Refresh токен для деактивации
    """
    
    refresh_token: str


class TokenCleanupRequest(BaseModel):
    """
    Схема запроса на очистку токенов.
    
    Позволяет указать параметры для очистки токенов.
    
    Attributes:
        user_id: ID пользователя для очистки токенов (опционально)
        days_old: Удалить токены старше указанного количества дней (опционально)
    """
    
    user_id: Optional[int] = None
    days_old: Optional[int] = None
