from pydantic import BaseModel, EmailStr, Field


# 🔐 Для логіну
class LoginСredentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    # grant_type: str = Field(default="password") -#f or future projects with OAuth2


class TokenModel(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# ✅ Відповідь при оновлені access токену через refresh
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
