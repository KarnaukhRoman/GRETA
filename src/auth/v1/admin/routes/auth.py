# auth.py
from datetime import timedelta, datetime, timezone
from os import access
from typing import Annotated

from fastapi import APIRouter, HTTPException, Security
from fastapi import Depends
from fastapi.security import (
    OAuth2PasswordRequestForm,
    HTTPBearer,
    HTTPAuthorizationCredentials,
    OAuth2PasswordBearer,
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.v1.admin.dal.admin_dal import AdminDAL
from auth.v1.admin.services.admin_service import AdminAppService

# from auth.v1.admin.services.admin_services import AdminService
from auth.v1.admin.services.auth_services import AuthService
from core.config import settings
from core.db import db_connector
from models import Admin
from schemas.auth import LoginСredentials, TokenModel, TokenResponse

router = APIRouter()

get_refresh_token = HTTPBearer()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_admin_dal(db: AsyncSession = Depends(db_connector.get_session)):
    return AdminDAL(db)


def get_auth_service():
    return AuthService()


def get_admin_app_service(
    admin_dal: AdminDAL = Depends(get_admin_dal),
    auth_service: AuthService = Depends(get_auth_service),
):
    return AdminAppService(admin_dal, auth_service)


@router.post("/login", response_model=TokenModel)
async def login(
    # credentials: LoginСredentials,
    credentials: Annotated[OAuth2PasswordRequestForm, Depends()],
    auth_service=Depends(get_auth_service),
    db: AsyncSession = Depends(db_connector.get_session),
):
    user = await AdminDAL(db).get_by_email(credentials.username)
    if not user or not auth_service.verify_password(
        credentials.password, user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = await auth_service.create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "is_super_admin": user.is_super_admin,
        }
    )
    refresh_token = await auth_service.create_refresh_token(data={"sub": str(user.id)})
    
    # Используем GenericRefreshTokenDAL для создания токена
    admin_dal = AdminDAL(db)
    await admin_dal.refresh_tokens.create_token(
        user_id=user.id,
        token_hash=refresh_token,  # В реальном приложении нужно хешировать токен
        expires_at=datetime.now(timezone.utc) + timedelta(days=auth_service.JWT_REFRESH_DAY)
    )
    
    return {
        # "first_name": user.first_name,
        # "last_name": user.last_name,
        # "is_super_admin": user.is_super_admin,
        # "email": user.email
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


# todo Renewing an expired token
@router.post("/refresh")
async def refresh_token(
    request: TokenResponse,
    admin_app_service: AdminAppService = Depends(get_admin_app_service),
):

    return {"access_token": "new_token"}


@router.post("/logout")
async def logout():
    return {"message": "Logged out"}


# @router.get("/me")
# async def get_current_admin(
#     token: Annotated[str, Depends(oauth2_scheme)],
#     db: AsyncSession = Depends(db_connector.get_session),
# ):
#     auth_service = AuthService()
#     user_data = await auth_service.get_user_data_from_token(token)
#     user = await AdminDAL(db).get_user_by_id(int(user_data.id))
#     if not user:
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid authentication credentials",
#             headers={"WWW-Authenticate": "Bearer"},
#         )
#     return {
#         "first_name": user.first_name,
#         "last_name": user.last_name,
#         "is_super_admin": user.is_super_admin,
#         "email": user.email,
#         "token": token,
#         "user": user_data,
#     }
