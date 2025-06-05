from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional

class AdminBase(BaseModel):
    first_name: str = Field(..., max_length=45)
    last_name: str = Field(..., max_length=45)
    email: EmailStr

class AdminCreate(AdminBase):
    password: str = Field(..., min_length=6)
    refresh_token: str
    token_expires_at: datetime
    is_super_admin: Optional[bool] = False

class AdminRead(AdminBase):
    id: int
    refresh_token: str
    token_expires_at: datetime
    created_at: datetime
    updated_at: Optional[datetime]
    is_super_admin: Optional[bool]

    class Config:
        orm_mode = True

class AdminUpdate(BaseModel):
    first_name: Optional[str] = Field(None, max_length=45)
    last_name: Optional[str] = Field(None, max_length=45)
    email: Optional[EmailStr]
    password: Optional[str] = Field(None, min_length=6)
    refresh_token: Optional[str]
    token_expires_at: Optional[datetime]
    is_super_admin: Optional[bool]
