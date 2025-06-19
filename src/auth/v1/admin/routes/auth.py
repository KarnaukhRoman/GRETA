# auth.py
from datetime import timedelta, datetime, timezone
from os import access
from typing import Annotated, Optional

from fastapi import APIRouter, HTTPException, Security, Request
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
from auth.v1.admin.services.auth_services import AuthService
from auth.v1.admin.services.token_service import TokenService
from core.config import settings
from core.db import db_connector
from models import Admin
from schemas.auth import (
    LoginСredentials, 
    TokenModel, 
    TokenResponse, 
    RefreshTokenRequest,
    LogoutRequest,
    TokenStats
)

router = APIRouter()

get_refresh_token = HTTPBearer()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_admin_dal(db: AsyncSession = Depends(db_connector.get_session)):
    """
    Dependency для получения AdminDAL.
    
    Создает и возвращает экземпляр AdminDAL с переданной сессией БД.
    
    Args:
        db: Асинхронная сессия базы данных
        
    Returns:
        AdminDAL: Экземпляр AdminDAL
    """
    return AdminDAL(db)


def get_auth_service():
    """
    Dependency для получения AuthService.
    
    Создает и возвращает экземпляр AuthService.
    
    Returns:
        AuthService: Экземпляр AuthService
    """
    return AuthService()


def get_token_service(auth_service: AuthService = Depends(get_auth_service)):
    """
    Dependency для получения TokenService.
    
    Создает и возвращает экземпляр TokenService с переданным AuthService.
    
    Args:
        auth_service: Сервис аутентификации
        
    Returns:
        TokenService: Экземпляр TokenService
    """
    return TokenService(auth_service)


def get_admin_app_service(
    admin_dal: AdminDAL = Depends(get_admin_dal),
    auth_service: AuthService = Depends(get_auth_service),
):
    """
    Dependency для получения AdminAppService.
    
    Создает и возвращает экземпляр AdminAppService с переданными зависимостями.
    
    Args:
        admin_dal: DAL для работы с администраторами
        auth_service: Сервис аутентификации
        
    Returns:
        AdminAppService: Экземпляр AdminAppService
    """
    return AdminAppService(admin_dal, auth_service)


@router.post("/login", response_model=TokenModel)
async def login(
    credentials: Annotated[OAuth2PasswordRequestForm, Depends()],
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    token_service: TokenService = Depends(get_token_service),
    db: AsyncSession = Depends(db_connector.get_session),
):
    """
    Вход в систему с созданием access и refresh токенов.
    
    Аутентифицирует пользователя по email и паролю, создает
    access и refresh токены, сохраняет refresh токен в базе данных
    с информацией об устройстве.
    
    Args:
        credentials: Форма с учетными данными (email, password)
        request: HTTP запрос для извлечения информации об устройстве
        auth_service: Сервис аутентификации
        token_service: Сервис для работы с токенами
        db: Сессия базы данных
        
    Returns:
        TokenModel: Модель с access и refresh токенами
        
    Raises:
        HTTPException: Если учетные данные неверны
    """
    user = await AdminDAL(db).get_by_email(credentials.username)
    if not user or not auth_service.verify_password(
        credentials.password, user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Создаем токены
    access_token = await auth_service.create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "is_super_admin": user.is_super_admin,
        }
    )
    refresh_token = await auth_service.create_refresh_token(data={"sub": str(user.id)})
    
    # Сохраняем refresh токен в БД
    await token_service.create_refresh_token_record(
        admin_dal=AdminDAL(db),
        user_id=user.id,
        refresh_token=refresh_token,
        request=request
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    token_service: TokenService = Depends(get_token_service),
    db: AsyncSession = Depends(db_connector.get_session),
):
    """
    Обновление access токена через refresh токен.
    
    Валидирует refresh токен, проверяет его в базе данных,
    получает данные пользователя и создает новый access токен.
    
    Args:
        request: Запрос с refresh токеном
        token_service: Сервис для работы с токенами
        db: Сессия базы данных
        
    Returns:
        TokenResponse: Модель с новым access токеном
        
    Raises:
        HTTPException: Если refresh токен невалиден или пользователь не найден
    """
    admin_dal = AdminDAL(db)
    
    # Валидируем refresh токен
    token_data = await token_service.validate_refresh_token(
        admin_dal=admin_dal,
        refresh_token=request.refresh_token
    )
    
    # Получаем пользователя
    user = await admin_dal.get_by_id(token_data["user_id"])
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    
    # Создаем новый access токен
    new_access_token = await token_service.auth_service.create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "is_super_admin": user.is_super_admin,
        }
    )
    
    return {
        "access_token": new_access_token,
        "token_type": "bearer",
    }


@router.post("/logout")
async def logout(
    logout_request: LogoutRequest,
    token_service: TokenService = Depends(get_token_service),
    db: AsyncSession = Depends(db_connector.get_session),
):
    """
    Выход из системы с отзывом токенов.
    
    Поддерживает несколько режимов выхода:
    - Отзыв только текущего токена
    - Отзыв всех токенов пользователя (кроме текущего)
    - Простое подтверждение выхода без отзыва
    
    Args:
        logout_request: Запрос с параметрами выхода
        token_service: Сервис для работы с токенами
        db: Сессия базы данных
        
    Returns:
        dict: Сообщение о результате операции
    """
    admin_dal = AdminDAL(db)
    
    if logout_request.revoke_all and logout_request.refresh_token:
        # Отзываем все токены пользователя, кроме текущего
        token_hash = token_service.hash_token(logout_request.refresh_token)
        revoked_count = await token_service.revoke_all_user_tokens(
            admin_dal=admin_dal,
            user_id=1,  # TODO: получить из токена
            exclude_token_hash=token_hash,
            reason="logout_all"
        )
        return {
            "message": f"Logged out. {revoked_count} other sessions revoked."
        }
    
    elif logout_request.refresh_token:
        # Отзываем только текущий токен
        revoked = await token_service.revoke_refresh_token(
            admin_dal=admin_dal,
            refresh_token=logout_request.refresh_token,
            reason="logout"
        )
        return {
            "message": "Logged out successfully" if revoked else "Token not found"
        }
    
    else:
        return {"message": "No action taken"}


@router.get("/tokens/stats", response_model=TokenStats)
async def get_token_stats(
    user_id: int,
    token_service: TokenService = Depends(get_token_service),
    db: AsyncSession = Depends(db_connector.get_session),
):
    """
    Получение статистики токенов пользователя.
    
    Возвращает подробную статистику по токенам:
    общее количество, активные, просроченные, отозванные.
    
    Args:
        user_id: ID пользователя для получения статистики
        token_service: Сервис для работы с токенами
        db: Сессия базы данных
        
    Returns:
        TokenStats: Модель со статистикой токенов
    """
    admin_dal = AdminDAL(db)
    stats = await token_service.get_user_token_stats(
        admin_dal=admin_dal,
        user_id=user_id
    )
    return TokenStats(**stats)


@router.delete("/tokens/cleanup")
async def cleanup_tokens(
    user_id: Optional[int] = None,
    token_service: TokenService = Depends(get_token_service),
    db: AsyncSession = Depends(db_connector.get_session),
):
    """
    Очистка просроченных токенов.
    
    Удаляет токены, у которых expires_at <= текущее время.
    Может очищать токены конкретного пользователя или всех пользователей.
    
    Args:
        user_id: ID пользователя для очистки (None для всех пользователей)
        token_service: Сервис для работы с токенами
        db: Сессия базы данных
        
    Returns:
        dict: Сообщение с количеством удаленных токенов
    """
    admin_dal = AdminDAL(db)
    cleaned_count = await token_service.cleanup_expired_tokens(
        admin_dal=admin_dal,
        user_id=user_id
    )
    return {
        "message": f"Cleaned up {cleaned_count} expired tokens",
        "cleaned_count": cleaned_count
    }
