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
from auth.v1.admin.depends.permissions import require_admin, require_super_admin

# from auth.v1.admin.services.admin_repo import AdminAppService
from auth.v1.admin.services.auth_services import AuthService
from core.config import settings
from models import Admin
from src.auth.v1.admin.schemas.admin_schema import AdminCreate, AdminResponse
from auth.v1.admin.services.admin_service import AdminAppService
from core.db import db_connector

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
async def get_current_admin(current_admin = Depends(require_admin)):
    return current_admin


# Show all admins
@router.get("/", response_model=List[AdminResponse])
async def get_all_admins(
    status: AdminStatus = Query(
        AdminStatus.ACTIVE, description="Filter student: active, inactive or all"
    ),
    current_admin = Depends(require_admin),
    admin_app_service: AdminAppService = Depends(get_admin_app_service),
):
    admins = await admin_app_service.service_get_all_admins(status)
    return admins
    # return [{"id": 1, "name": "Admin 1"}]


# Get admin statistics - ДОЛЖЕН БЫТЬ ПЕРЕД ЭНДПОИНТАМИ С ПАРАМЕТРАМИ
@router.get("/stats")
async def get_admin_stats(
    current_admin = Depends(require_admin),
    admin_app_service: AdminAppService = Depends(get_admin_app_service),
):
    """
    Получает статистику по администраторам.
    
    Returns:
        dict: Статистика с количеством активных, неактивных и общим количеством админов
    """
    stats = await admin_app_service.service_get_admin_stats()
    return stats


# Show admin by id
@router.get("/{id}", response_model=AdminResponse)
async def get_user(
    id: int, 
    current_admin = Depends(require_admin),
    admin_app_service=Depends(get_admin_app_service)
):
    admin = await admin_app_service.service_get_admin_by_id(id)
    return admin


# Create new admin
@router.post("/", response_model=AdminResponse)
async def create_admin(
    data_admin: AdminCreate,
    current_admin = Depends(require_admin),
    admin_app_service: AdminAppService = Depends(get_admin_app_service),
):
    new_admin = await admin_app_service.service_create_admin(data_admin)
    return new_admin
    # return {"message": "Admin created"}


# Edit admin information
@router.put("/{id}")
async def update_admin(
    id: int,
    update_data: AdminUpdate,
    current_admin = Depends(require_admin),
    admin_app_service: AdminAppService = Depends(get_admin_app_service),
):
    updated_admin = await admin_app_service.service_update_admin(id, update_data)
    return updated_admin


# todo Disable administrator
@router.patch("/disable/{id}")
async def disable_admin(
    id: int,
    current_admin = Depends(require_admin)
):
    return {"message": f"Admin {id} disabled"}


@router.delete("/{id}")
async def delete_admin(
    id: int,
    current_admin = Depends(require_super_admin),
    admin_app_service: AdminAppService = Depends(get_admin_app_service),
):
    deleted_admin = await admin_app_service.service_delete_admin(id, current_admin)

    # return deleted_admin
    return deleted_admin
