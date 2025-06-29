from enum import Enum
from typing import List

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from auth.v1.admin.schemas.employer_schema import (
    EmployerCreateSchema,
    EmployerCreateResponseSchema,
    EmployerSafeResponseSchema,
    EmployerUpdateSchema,
    EmployerStatusUpdate,
)
from auth.v1.admin.services.auth_services import AuthService
from auth.v1.admin.services.employer_serveces import EmployerAppService
from auth.v1.admin.dal.employer_dal import EmployerDAL
from auth.v1.admin.depends.permissions import require_admin, require_super_admin
from core.db import db_connector

router = APIRouter()


class EmployerStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ALL = "all"


def get_auth_service() -> AuthService:
    return AuthService()


def get_employer_dal(
    db: AsyncSession = Depends(db_connector.get_session),
) -> EmployerDAL:
    return EmployerDAL(db)


def get_employer_app_service(
    employer_dal: EmployerDAL = Depends(get_employer_dal),
    auth_service: AuthService = Depends(get_auth_service),
) -> EmployerAppService:
    return EmployerAppService(employer_dal, auth_service)


@router.get("/", response_model=List[EmployerSafeResponseSchema])
async def list_employers(
    status: EmployerStatus = Query(
        EmployerStatus.ACTIVE, description="Filter employer: active, inactive or all"
    ),
    current_admin = Depends(require_admin),
    employer_app_service: EmployerAppService = Depends(get_employer_app_service),
):
    try:
        employers = await employer_app_service.service_get_all_employers(status)
        return employers
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Get employer statistics - ДОЛЖЕН БЫТЬ ПЕРЕД ЭНДПОИНТАМИ С ПАРАМЕТРАМИ
@router.get("/stats")
async def get_employer_stats(
    current_admin = Depends(require_admin),
    employer_app_service: EmployerAppService = Depends(get_employer_app_service),
):
    """
    Получает статистику по работодателям.
    
    Returns:
        dict: Статистика с количеством активных, неактивных и общим количеством работодателей
    """
    stats = await employer_app_service.service_get_employer_stats()
    return stats


@router.get("/{id}", response_model=EmployerSafeResponseSchema)
async def get_employer(
    id: int,
    current_admin = Depends(require_admin),
    employer_app_service: EmployerAppService = Depends(get_employer_app_service),
):
    employer = await employer_app_service.service_get_employer_with_profile_by_id(
        int(id)
    )
    return employer


@router.post("/", response_model=EmployerCreateResponseSchema)
async def create_employer(
    employer_data: EmployerCreateSchema,
    current_admin = Depends(require_admin),
    employer_app_service: EmployerAppService = Depends(get_employer_app_service),
):
    new_employer = await employer_app_service.service_create_employer(employer_data)
    return new_employer


@router.put("/{id}")
async def update_employer(
    id: int,
    employer_data: EmployerUpdateSchema,
    current_admin = Depends(require_admin),
    employer_app_service: EmployerAppService = Depends(get_employer_app_service),
):
    print(f"Employer ID {id}")
    print(f"Employer data {employer_data}")
    try:
        updated_employer = await employer_app_service.service_update_employer(
            id, employer_data
        )
        return updated_employer
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{id}")
async def delete_employer(
    id: int,
    current_admin = Depends(require_super_admin),
    employer_app_service: EmployerAppService = Depends(get_employer_app_service),
):
    try:
        result = await employer_app_service.service_delete_employer(id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{id}/status")
async def disable_employer(
    id: int,
    status: EmployerStatusUpdate,  # Очікує {"is_active": true/false}
    current_admin = Depends(require_admin),
    employer_app_service: EmployerAppService = Depends(get_employer_app_service),
):
    try:
        update_employer = await employer_app_service.service_update_employer_status(
            id, status.is_active
        )
        return {
            "id": update_employer.id,
            "email": update_employer.email,
            "is_active": update_employer.is_active,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/reset-password/{id}")
async def reset_employer_password(
    id: int,
    current_admin = Depends(require_admin)
):
    return {"message": f"Employer {id} password reset"}
