# LoginRequest, TokenResponse
from pydantic import BaseModel, EmailStr, Field


# 🔐 Для логіну
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=10)


# ✅ Відповідь при успішному логіні
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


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
        orm_mode = True


# 🔄 Опціонально — для оновлення пароля
class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6, max_length=10)
