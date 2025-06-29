from enum import Enum
from typing import List

from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.dependencies.utils import request_body_to_args
from sqlalchemy.ext.asyncio import AsyncSession

from auth.v1.admin.schemas.student_schema import (
    StudentSchema,
    StudentCreateSchema,
    StudentCreateResponseSchema,
    StudentSafeResponseSchema,
    StudentUpdateSchema,
    StudentStatusUpdate,
)
from auth.v1.admin.services.auth_services import AuthService
from auth.v1.admin.services.student_serveces import StudentAppService
from auth.v1.admin.dal.student_dal import StudentDAL
from auth.v1.admin.depends.permissions import require_admin, require_super_admin
from core.db import db_connector

router = APIRouter()


class StudentStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ALL = "all"


def get_auth_service() -> AuthService:
    return AuthService()


def get_student_dal(db: AsyncSession = Depends(db_connector.get_session)) -> StudentDAL:
    return StudentDAL(db)


def get_student_app_service(
    student_dal: StudentDAL = Depends(get_student_dal),
    auth_service: AuthService = Depends(get_auth_service),
) -> StudentAppService:
    return StudentAppService(student_dal, auth_service)


@router.get("/stats")
async def get_student_stats(
    current_admin = Depends(require_admin),
    student_app_service: StudentAppService = Depends(get_student_app_service),
):
    """
    Получает статистику по студентам.
    
    Returns:
        dict: Статистика с количеством активных, неактивных и общим количеством студентов
    """
    stats = await student_app_service.service_get_student_stats()
    return stats


@router.get("/", response_model=List[StudentSafeResponseSchema])
async def list_students(
    status: StudentStatus = Query(
        StudentStatus.ACTIVE, description="Filter students: active, inactive or all"
    ),
    current_admin = Depends(require_admin),
    student_app_service: StudentAppService = Depends(get_student_app_service),
):
    try:
        students = await student_app_service.service_get_all_students(status)
        return students
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{id}", response_model=StudentSchema)
async def get_student_by_id(
    id: int,
    current_admin = Depends(require_admin),
    student_app_service: StudentAppService = Depends(get_student_app_service),
):
    student = await student_app_service.service_get_student_with_profile_by_id(int(id))
    return student


@router.post("/", response_model=StudentCreateResponseSchema)
async def create_student(
    student_data: StudentCreateSchema,
    current_admin = Depends(require_admin),
    student_app_service: StudentAppService = Depends(get_student_app_service),
):
    new_student = await student_app_service.service_create_student(student_data)
    return new_student


@router.put("/{id}", response_model=StudentSafeResponseSchema)
async def update_student(
    id: int,
    student_data: StudentUpdateSchema,
    current_admin = Depends(require_admin),
    student_app_service: StudentAppService = Depends(get_student_app_service),
):
    print(f"Received id {id}")
    print(f"Received data {student_data}")
    try:
        updated_student = await student_app_service.service_update_student(
            id, student_data
        )
        return updated_student
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{id}")
async def delete_student(
    id: int, 
    current_admin = Depends(require_super_admin),
    student_app_service: StudentAppService = Depends(get_student_app_service)
):
    try:
        result = await student_app_service.service_delete_student(id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{id}/status")
async def status_student(
    id: int,
    status: StudentStatusUpdate,  # Очікує {"is_active": true/false}
    current_admin = Depends(require_admin),
    student_app_service: StudentAppService = Depends(get_student_app_service),
):
    try:
        update_student = await student_app_service.service_update_student_status(
            id, status.is_active
        )
        return {
            "id": update_student.id,
            "email": update_student.email,
            "is_active": update_student.is_active,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/reset-password/{id}")
async def reset_student_password(
    id: int,
    current_admin = Depends(require_admin)
):
    return {"message": f"Student {id} password reset"}


@router.patch("/assign-role/{id}")
async def assign_student_role(
    id: int,
    current_admin = Depends(require_admin)
):
    return {"message": f"Role assigned to student {id}"}
