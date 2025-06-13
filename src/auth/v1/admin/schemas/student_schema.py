from datetime import datetime
from typing import Optional, Annotated, List

from pydantic import BaseModel, Field, constr, EmailStr


class StudentProfileSchema(BaseModel):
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


class StudentProfileUpdateSchema(BaseModel):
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


class StudentSchema(BaseModel):
    id: int
    email: str
    student_profile: StudentProfileSchema | None  # None — якщо профілю ще немає

    class Config:
        from_attributes = True


class StudentCreateSchema(BaseModel):
    email: EmailStr
    password: str
    is_active: bool = True
    student_profile: Optional[StudentProfileSchema] = None


class StudentCreateResponseSchema(BaseModel):
    id: int
    email: EmailStr
    is_active: bool = True
    student_profile: Optional[StudentProfileSchema] = None

    class Config:
        from_attributes = True


class StudentUpdateSchema(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    # for production
    # password: Optional[str] = Field(
    #     min_length=8,
    #     pattern=r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).*$",  # Приклад: 1 велика, 1 мала, 1 цифра
    # )
    is_active: Optional[bool] = None  # Виправлено синтаксис
    student_profile: Optional[StudentProfileUpdateSchema] = None


class StudentProfileResponseSchema(BaseModel):
    """Схема профілю для відповіді"""

    id: int
    first_name: str
    last_name: str
    phone_number: Optional[str] = None
    student_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StudentRoleResponseSchema(BaseModel):
    """Схема ролі користувача для відповіді"""

    id: int
    name: str
    # Додайте інші поля ролі

    class Config:
        from_attributes = True


class StudentFullResponseSchema(BaseModel):
    """Повна схема користувача для відповіді"""

    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime
    updated_at: datetime
    student_profile: Optional[StudentProfileResponseSchema] = None
    user_roles: List[StudentRoleResponseSchema] = []
    # НЕ включаємо password в відповідь!

    class Config:
        from_attributes = True


class StudentSafeResponseSchema(BaseModel):
    """Безпечна схема користувача (без службових даних)"""

    id: int
    email: EmailStr
    is_active: bool
    student_profile: Optional[StudentProfileResponseSchema] = None
    # Без created_at, updated_at, user_roles для простішої відповіді

    class Config:
        from_attributes = True


# Класс, який контролює вхідні дані при зміні статусу користувача
class StudentStatusUpdate(BaseModel):
    is_active: bool
