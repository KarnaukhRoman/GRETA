from click import Tuple
from pydantic import BaseModel, EmailStr, Field, validator
from typing import List, Tuple

from typing_extensions import Union

from src.schemas.roles import RoleEnum


class UserModel(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=10)
    role: Tuple[RoleEnum]

    @validator("role", pre=True)
    def convert_role_to_tuple(cls, v: Union[List[RoleEnum], RoleEnum, Tuple[RoleEnum, ...]]):
        # Якщо прийшов список — перетворюємо на кортеж
        if isinstance(v, list):
            return tuple(v)
        # Якщо прийшла одна роль (не послідовність) — теж зробимо кортеж
        if isinstance(v, RoleEnum):
            return (v,)
        return v

    class Config:
        from_attributes = True


class UserRead(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    roles: List[RoleEnum]

    class Config:
        from_attributes = True