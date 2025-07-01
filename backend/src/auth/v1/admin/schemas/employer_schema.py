from datetime import datetime
from typing import Optional, Annotated, List

from pydantic import BaseModel, Field, constr, EmailStr


class EmployerProfileSchema(BaseModel):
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

    company_name: Optional[str] = None
    position: Optional[str] = None

    class Config:
        from_attributes = True


class EmployerProfileUpdateSchema(BaseModel):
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

    company_name: Optional[str] = None
    position: Optional[str] = None

    class Config:
        from_attributes = True


class EmployerSchema(BaseModel):
    id: int
    email: str
    profile: EmployerProfileSchema | None  # None — якщо профілю ще немає

    class Config:
        from_attributes = True


class EmployerCreateSchema(BaseModel):
    email: EmailStr
    password: str
    is_active: bool = True
    profile: Optional[EmployerProfileSchema] = None


class EmployerCreateResponseSchema(BaseModel):
    id: int
    email: EmailStr
    is_active: bool = True
    profile: Optional[EmployerProfileSchema] = None

    class Config:
        from_attributes = True


class EmployerUpdateSchema(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    # for production
    # password: Optional[str] = Field(
    #     min_length=8,
    #     pattern=r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).*$",  # Приклад: 1 велика, 1 мала, 1 цифра
    # )
    is_active: Optional[bool] = None  # Виправлено синтаксис
    profile: Optional[EmployerProfileUpdateSchema] = None


class EmployerProfileResponseSchema(BaseModel):
    """Схема профілю для відповіді"""

    id: int
    first_name: str
    last_name: str
    phone_number: Optional[str] = None
    employer_id: int
    company_name: Optional[str] = None
    position: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EmployerRoleResponseSchema(BaseModel):
    """Схема ролі користувача для відповіді"""

    id: int
    name: str
    # Додайте інші поля ролі

    class Config:
        from_attributes = True


class EmployerFullResponseSchema(BaseModel):
    """Повна схема користувача для відповіді"""

    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime
    updated_at: datetime
    profile: Optional[EmployerProfileResponseSchema] = None
    user_roles: List[EmployerRoleResponseSchema] = []
    # НЕ включаємо password в відповідь!

    class Config:
        from_attributes = True


class EmployerSafeResponseSchema(BaseModel):
    """Безпечна схема користувача (без службових даних)"""

    id: int
    email: EmailStr
    is_active: bool
    profile: Optional[EmployerProfileResponseSchema] = None
    # Без created_at, updated_at, user_roles для простішої відповіді

    class Config:
        from_attributes = True


# Класс, який контролює вхідні дані при зміні статусу користувача
class EmployerStatusUpdate(BaseModel):
    is_active: bool
