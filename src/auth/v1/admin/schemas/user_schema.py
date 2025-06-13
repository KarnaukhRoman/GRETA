from datetime import datetime
from typing import Optional, Annotated, List

from pydantic import BaseModel, Field, constr, EmailStr


class UserProfileSchema(BaseModel):
    first_name: str
    last_name: str
    phone_number: Optional[
        Annotated[
            str,
            Field(
                pattern=r"^\+?[0-9]{10,15}$",
                description="Phone number in international format, e.g. +380501234567",
            ),
        ]
    ] = None
    # age: Optional[int] = None

    class Config:
        from_attributes = True


class UserProfileUpdateSchema(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_number: Optional[
        Annotated[
            str,
            Field(
                pattern=r"^\+?[0-9]{10,15}$",
                description="Phone number in international format, e.g. +380501234567",
            ),
        ]
    ] = None

    class Config:
        from_attributes = True


class UserSchema(BaseModel):
    id: int
    email: str
    user_profile: UserProfileSchema | None  # None — якщо профілю ще немає

    class Config:
        from_attributes = True


class UserCreateSchema(BaseModel):
    email: EmailStr
    password: str
    is_active: bool = True
    user_profile: Optional[UserProfileSchema] = None


class UserCreateResponseSchema(BaseModel):
    id: int
    email: EmailStr
    is_active: bool = True
    user_profile: Optional[UserProfileSchema] = None

    class Config:
        from_attributes = True


class UserUpdateSchema(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    # for production
    # password: Optional[str] = Field(
    #     min_length=8,
    #     pattern=r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).*$",  # Приклад: 1 велика, 1 мала, 1 цифра
    # )
    is_active: Optional[bool] = None  # Виправлено синтаксис
    user_profile: Optional[UserProfileUpdateSchema] = None


class UserProfileResponseSchema(BaseModel):
    """Схема профілю для відповіді"""

    id: int
    first_name: str
    last_name: str
    phone_number: Optional[str] = None
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserRoleResponseSchema(BaseModel):
    """Схема ролі користувача для відповіді"""

    id: int
    name: str
    # Додайте інші поля ролі

    class Config:
        from_attributes = True


class UserFullResponseSchema(BaseModel):
    """Повна схема користувача для відповіді"""

    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime
    updated_at: datetime
    user_profile: Optional[UserProfileResponseSchema] = None
    user_roles: List[UserRoleResponseSchema] = []
    # НЕ включаємо password в відповідь!

    class Config:
        from_attributes = True


class UserSafeResponseSchema(BaseModel):
    """Безпечна схема користувача (без службових даних)"""

    id: int
    email: EmailStr
    is_active: bool
    user_profile: Optional[UserProfileResponseSchema] = None
    # Без created_at, updated_at, user_roles для простішої відповіді

    class Config:
        from_attributes = True


# Класс, який контролює вхідні дані при зміні статусу користувача
class UserStatusUpdate(BaseModel):
    is_active: bool
