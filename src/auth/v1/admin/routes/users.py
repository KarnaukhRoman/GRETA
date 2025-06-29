# users.py
from enum import Enum
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from auth.v1.admin.schemas.user_schema import (
    UserSchema,
    UserCreateSchema,
    UserCreateResponseSchema,
    UserUpdateSchema,
    UserSafeResponseSchema,
    UserStatusUpdate,
)
from auth.v1.admin.services.auth_services import AuthService
from auth.v1.admin.dal.user_dal import UserDAL
from auth.v1.admin.services.user_serveces import UserAppService
from auth.v1.admin.depends.permissions import require_admin, require_super_admin
from core.db import db_connector

router = APIRouter()


class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ALL = "all"


def get_auth_service() -> AuthService:
    return AuthService()


def get_user_dal(db: AsyncSession = Depends(db_connector.get_session)) -> UserDAL:
    return UserDAL(db)


def get_user_app_service(
    user_dal: UserDAL = Depends(get_user_dal),
    auth_service: AuthService = Depends(get_auth_service),
) -> UserAppService:
    return UserAppService(user_dal, auth_service)


# DONE Completed 11.06.2025
@router.get("/", response_model=List[UserSafeResponseSchema])
async def list_users(
    status: UserStatus = Query(
        UserStatus.ACTIVE, description="Filter users: active, inactive or all"
    ),
    current_admin = Depends(require_admin),
    user_app_service: UserAppService = Depends(get_user_app_service),
):

    try:
        users = await user_app_service.service_get_all_users(status)
        return users
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # return [{"id": 1, "name": "User 1"}]


# Get user statistics - ДОЛЖЕН БЫТЬ ПЕРЕД ЭНДПОИНТАМИ С ПАРАМЕТРАМИ
@router.get("/stats")
async def get_user_stats(
    current_admin = Depends(require_admin),
    user_app_service: UserAppService = Depends(get_user_app_service),
):
    """
    Получает статистику по пользователям.

    Returns:
        dict: Статистика с количеством активных, неактивных и общим количеством пользователей
    """
    stats = await user_app_service.service_get_user_stats()
    return stats


# TODO: добавить функцию отримання користувача по id
# DONE: completed 11.06.2025
@router.get("/{id}", response_model=UserSchema)
async def get_user_by_id(
    id: int,
    current_admin = Depends(require_admin),
    user_app_service: UserAppService = Depends(get_user_app_service),
):
    user = await user_app_service.service_get_user_with_profile_by_id(int(id))
    return user


# TODO: добавить функцию создания пользователя
# DONE: виконано 11.06.2025
@router.post("/", response_model=UserCreateResponseSchema)
async def create_user(
    user_data: UserCreateSchema,
    current_admin = Depends(require_admin),
    user_app_service: UserAppService = Depends(get_user_app_service),
):
    new_user = await user_app_service.service_create_user(user_data)
    return new_user


# TODO добавить функцию изменения пользователя
# DONE виконано 11.06.2025
@router.put("/{id}", response_model=UserSafeResponseSchema)
async def update_user(
    id: int,
    user_data: UserUpdateSchema,
    current_admin = Depends(require_admin),
    user_app_service: UserAppService = Depends(get_user_app_service),
):

    try:
        updated_user = await user_app_service.service_update_user(id, user_data)
        return updated_user
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# TODO добавить функцию удаления пользователя
# DONE completed 11/06/2025
@router.delete("/{id}")
async def delete_user(
    id: int, 
    current_admin = Depends(require_super_admin),
    user_app_service: UserAppService = Depends(get_user_app_service)
):
    try:
        result = await user_app_service.service_delete_user(id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/reset-password/{id}")
async def reset_user_password(
    id: int,
    current_admin = Depends(require_admin)
):
    return {"message": f"User {id} password reset"}


@router.patch("/assign-role/{id}")
async def assign_user_role(
    id: int,
    current_admin = Depends(require_admin)
):
    return {"message": f"Role assigned to user {id}"}


# TODO добавить функцию девктивации пользователя
# DONE completed 11.06.2025
@router.patch("/{id}/status")
async def status_user(
    id: int,
    status: UserStatusUpdate,  # Очікує {"is_active": true/false}
    current_admin = Depends(require_admin),
    user_app_service: UserAppService = Depends(get_user_app_service),
):
    try:
        update_user = await user_app_service.service_update_user_status(
            id, status.is_active
        )
        return {
            "id": update_user.id,
            "email": update_user.email,
            "is_active": update_user.is_active,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
