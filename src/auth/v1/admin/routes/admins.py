# admins.py
from enum import Enum
from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import (
    OAuth2PasswordBearer,
    HTTPBearer,
    HTTPAuthorizationCredentials,
)
from sqlalchemy.ext.asyncio import AsyncSession

from auth.v1.admin.dal.admin_dal import AdminDAL
from auth.v1.admin.schemas.admin_schema import AdminUpdate
from auth.v1.admin.schemas.schemas import UserDataFromToken

# from auth.v1.admin.services.admin_repo import AdminAppService
from auth.v1.admin.services.auth_services import AuthService
from core.config import settings
from models import Admin
from src.auth.v1.admin.schemas.admin_schema import AdminCreate, AdminOut
from auth.v1.admin.services.admin_service import AdminAppService
from core.db import db_connector
from auth.v1.admin.depends.admin_depends import (
    get_admin_service, 
    get_current_admin, 
    get_current_super_admin
)
from auth.v1.admin.schemas.admin_schema import (
    AdminResponse
)

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=settings.api.v1_admin.auth + "/login")

security = HTTPBearer()


def get_auth_service() -> AuthService:
    return AuthService()


def get_admin_dal(db: AsyncSession = Depends(db_connector.get_session)) -> AdminDAL:
    return AdminDAL(db)


def get_admin_app_service(
    admin_dal: AdminDAL = Depends(get_admin_dal),
    auth_service: AuthService = Depends(get_auth_service),
):
    return AdminAppService(admin_dal, auth_service)


def get_current_user_method():
    auth_service = get_auth_service()
    return auth_service.get_current_user


class AdminStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ALL = "all"


# todo подумать над объединением просмотра профилей
# DONE 13.06.2025
@router.get("/me")
async def get_current_admin(current_user: dict = Depends(get_current_user_method())):

    return current_user


# Show all admins
@router.get("/all", response_model=List[AdminOut])
async def get_all_admins(
    status: AdminStatus = Query(
        AdminStatus.ACTIVE, description="Filter student: active, inactive or all"
    ),
    admin_app_service: AdminAppService = Depends(get_admin_app_service),
):

    admins = await admin_app_service.service_get_all_admins(status)
    return admins
    # return [{"id": 1, "name": "Admin 1"}]


# Show admin by id
@router.get("/{id}", response_model=AdminOut)
async def get_user(id: int, admin_app_service=Depends(get_admin_app_service)):
    admin = await admin_app_service.service_get_admin_by_id(id)
    return admin


# Create new admin
@router.post("/", response_model=AdminResponse, status_code=status.HTTP_201_CREATED)
async def create_admin(
    admin_data: AdminCreate,
    admin_service=Depends(get_admin_service),
    current_admin: Admin = Depends(get_current_super_admin)
):
    """
    Создает нового администратора.
    
    Доступно только супер-администраторам. Создает нового администратора
    с хешированным паролем и возвращает его данные.
    
    Args:
        admin_data: Данные для создания администратора
        admin_service: Сервис для работы с администраторами
        current_admin: Текущий супер-администратор
        
    Returns:
        AdminResponse: Созданный администратор
        
    Raises:
        HTTPException: Если администратор с таким email уже существует
    """
    try:
        admin = admin_service.create_admin(admin_data)
        return admin
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# Edit admin information
@router.put("/{id}")
async def update_admin(
    id: int,
    update_data: AdminUpdate,
    admin_app_service: AdminAppService = Depends(get_admin_app_service),
):
    updated_admin = await admin_app_service.service_update_admin(id, update_data)
    return updated_admin


# todo Disable administrator
@router.patch("/disable/{id}")
async def disable_admin(id: int):
    return {"message": f"Admin {id} disabled"}


@router.delete("/{id}")
async def delete_admin(
    id: int,
    current_user: dict = Depends(get_current_user_method()),
    admin_app_service: AdminAppService = Depends(get_admin_app_service),
):
    deleted_admin = await admin_app_service.service_delete_admin(id, current_user)

    # return deleted_admin
    return deleted_admin


@router.get("/", response_model=List[AdminResponse])
async def get_admins(
    skip: int = 0,
    limit: int = 100,
    admin_service=Depends(get_admin_service),
    current_admin: Admin = Depends(get_current_admin)
):
    """
    Получает список всех администраторов с пагинацией.
    
    Доступно всем аутентифицированным администраторам.
    Возвращает список администраторов с поддержкой пагинации.
    
    Args:
        skip: Количество записей для пропуска
        limit: Максимальное количество записей
        admin_service: Сервис для работы с администраторами
        current_admin: Текущий аутентифицированный администратор
        
    Returns:
        List[AdminResponse]: Список администраторов
    """
    admins = admin_service.get_all_admins(skip=skip, limit=limit)
    return admins


@router.get("/{admin_id}", response_model=AdminResponse)
async def get_admin(
    admin_id: int,
    admin_service=Depends(get_admin_service),
    current_admin: Admin = Depends(get_current_admin)
):
    """
    Получает администратора по ID.
    
    Доступно всем аутентифицированным администраторам.
    Возвращает данные конкретного администратора.
    
    Args:
        admin_id: ID администратора
        admin_service: Сервис для работы с администраторами
        current_admin: Текущий аутентифицированный администратор
        
    Returns:
        AdminResponse: Данные администратора
        
    Raises:
        HTTPException: Если администратор не найден
    """
    admin = admin_service.get_admin_by_id(admin_id)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Администратор не найден"
        )
    return admin


@router.put("/{admin_id}", response_model=AdminResponse)
async def update_admin(
    admin_id: int,
    admin_data: AdminUpdate,
    admin_service=Depends(get_admin_service),
    current_admin: Admin = Depends(get_current_admin)
):
    """
    Обновляет данные администратора.
    
    Доступно всем аутентифицированным администраторам.
    Обновляет данные администратора, включая пароль если он передан.
    
    Args:
        admin_id: ID администратора для обновления
        admin_data: Новые данные администратора
        admin_service: Сервис для работы с администраторами
        current_admin: Текущий аутентифицированный администратор
        
    Returns:
        AdminResponse: Обновленный администратор
        
    Raises:
        HTTPException: Если администратор не найден
    """
    admin = admin_service.update_admin(admin_id, admin_data)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Администратор не найден"
        )
    return admin


@router.delete("/{admin_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_admin(
    admin_id: int,
    admin_service=Depends(get_admin_service),
    current_admin: Admin = Depends(get_current_super_admin)
):
    """
    Удаляет администратора по ID.
    
    Доступно только супер-администраторам. Удаляет администратора
    и все связанные с ним данные.
    
    Args:
        admin_id: ID администратора для удаления
        admin_service: Сервис для работы с администраторами
        current_admin: Текущий супер-администратор
        
    Raises:
        HTTPException: Если администратор не найден
    """
    success = admin_service.delete_admin(admin_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Администратор не найден"
        )
