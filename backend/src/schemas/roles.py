from enum import Enum

from pydantic import BaseModel


class RoleEnum(str, Enum):
    admin = "admin"
    prof = "prof"
    mentor = "mentor"
    referent = "referent"


class RoleBase(BaseModel):
    id: int
    name: RoleEnum
    class Config:
        from_attributes = True
