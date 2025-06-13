from typing import Optional

from pydantic import BaseModel, EmailStr


class AdminCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str


class AdminUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    is_super_admin: Optional[bool] = False


class AdminOut(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    is_super_admin: bool

    class Config:
        from_attributes = True
