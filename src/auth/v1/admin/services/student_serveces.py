from typing import List

from fastapi import HTTPException

from auth.v1.admin.schemas.student_schema import (
    StudentCreateResponseSchema,
    StudentUpdateSchema,
)
from auth.v1.admin.services.auth_services import AuthService
from auth.v1.admin.dal.student_dal import StudentDAL
from models import Student


class StudentAppService:
    def __init__(self, student_dal: StudentDAL, auth_service: AuthService):
        self.student_dal = student_dal
        self.auth_service = auth_service

    async def service_get_student_with_profile_by_id(self, id: int):
        existing_student = await self.student_dal.get_student_with_profile(id)
        if not existing_student:
            raise HTTPException(
                status_code=404, detail=f"Student with id {id} not exists"
            )
        return existing_student

    async def service_get_all_students(self, status) -> List[Student]:
        return await self.student_dal.get_all_students(status)

    async def service_create_student(self, student_data) -> StudentCreateResponseSchema:
        existing_student = await self.student_dal.get_student_by_email(
            student_data.email
        )
        if existing_student:
            raise HTTPException(
                status_code=400, detail="Student with this email already exists"
            )
        try:
            student_data.password = self.auth_service.get_password_hash(
                student_data.password
            )

            student_orm = await self.student_dal.create_student(student_data)
        except HTTPException as e:
            await self.student_dal.db.rollback()
            raise HTTPException(
                status_code=500,
                detail=f"Error creating student: {str(e)}",
            )
        return student_orm
        # return StudentCreateResponseSchema(
        #     id=student_orm.id,
        #     email=student_orm.email,
        #     is_active=student_orm.is_active,
        #     profile=(
        #         StudentProfileSchema.model_validate(student_profile_orm)
        #         if student_profile_orm
        #         else None
        #     ),
        # )

    async def service_update_student(
        self, student_id: int, student_data: StudentUpdateSchema
    ):
        existing_student = await self.student_dal.get_student_by_id(student_id)
        if not existing_student:
            raise ValueError(f"Student with id {student_id} not found")

        # Отримати тільки передані поля
        update_data = student_data.model_dump(exclude_unset=True)
        special_fields = {}

        if "email" in update_data:
            email_exists = await self.student_dal.check_email_exists(
                update_data["email"], exclude_student_id=student_id
            )
            if email_exists:
                raise ValueError("Email already exists")

        if "password" in update_data and update_data["password"] != "":
            special_fields["password"] = self.auth_service.get_password_hash(
                update_data["password"]
            )
            update_data.pop("password")  # Замінимо хешованим

        # Об'єднати основні дані з спеціально обробленими
        final_update_data = {**update_data, **special_fields}

        # Окремо обробити профіль
        profile_data = final_update_data.pop("profile", None)

        # Оновлення
        if final_update_data:
            await self.student_dal.update_student(student_id, final_update_data)

        if profile_data:
            await self.student_dal.update_student_profile(student_id, profile_data)

        return await self.student_dal.get_student_with_profile(student_id)

    async def service_update_student_status(self, student_id, status: bool):
        return await self.student_dal.update_student_status(student_id, status)

    async def service_get_student_stats(self):
        """
        Получает статистику по студентам.
        
        Returns:
            dict: Словарь со статистикой студентов
        """
        stats = await self.student_dal.get_stats()
        return stats

    async def service_delete_student(self, student_id: int) -> dict:
        """
        Алгоритм видалення користувача:
        1. Перевірити існування користувача
        2. Отримати інформацію про зв'язані дані (для логування)
        3. Видалити користувача (каскадне видалення спрацює автоматично)
        4. Повернути результат
        """

        # Крок 1: Перевірити існування користувача
        existing_student = await self.student_dal.get_student_with_relations(student_id)
        if not existing_student:
            raise HTTPException(
                status_code=404, detail=f"Student with id {id} not exists"
            )

        # Крок 2: Зібрати інформацію для логування
        deletion_info = {
            "student_id": student_id,
            "email": existing_student.email,
            "had_profile": existing_student.student_profile is not None,
        }

        # Крок 3: Видалити користувача
        was_deleted = await self.student_dal.delete_student(student_id)

        if not was_deleted:
            raise RuntimeError(f"Failed to delete student {student_id}")

        # Крок 4: Повернути результат
        return {
            "message": f"Student {student_id} deleted successfully",
            "deleted_student": {"id": student_id, "email": deletion_info["email"]},
            "cascaded_deletions": {"student_profile": deletion_info["had_profile"]},
        }
