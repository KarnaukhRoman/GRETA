# LoginRequest, TokenResponse
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, Union
from datetime import datetime
from schemas.auth import BaseUserDataFromToken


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


class AdminUserDataFromToken(BaseUserDataFromToken):
    """
    Схема для данных администратора из JWT токена.

    Наследует BaseUserDataFromToken и добавляет специфичные поля для администраторов.

    Attributes:
        is_admin: Флаг администратора (всегда True для админ токенов)
        is_super_admin: Флаг супер-администратора
    """

    sub: Union[int, str]  # принимать и int, и str
    user_type: str = "admin"  # значение по умолчанию
    is_admin: bool = True  # значение по умолчанию
    is_super_admin: bool = False
    exp: Union[datetime, int]  # принимать и datetime, и timestamp
    iat: Union[datetime, int]  # принимать и datetime, и timestamp

    @validator("sub", pre=True)
    def convert_sub_to_int(cls, v):
        """Конвертирует sub в int, если передан как строка"""
        return int(v) if isinstance(v, str) else v

    @validator("exp", "iat", pre=True)
    def convert_timestamps(cls, v):
        """Конвертирует timestamp в datetime, если передан как int"""
        if isinstance(v, int):
            return datetime.fromtimestamp(v)
        return v

    class Config:
        extra = "ignore"  # ігноруємо зайві поля
        validate_by_name = True  # дозволяє використовувати 'id' при створенні об'єкта


# Для обратной совместимости (можно будет удалить позже)
class UserDataFromToken(AdminUserDataFromToken):
    pass
