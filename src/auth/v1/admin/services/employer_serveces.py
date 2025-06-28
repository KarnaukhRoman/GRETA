from typing import List

from fastapi import HTTPException

from auth.v1.admin.schemas.employer_schema import (
    EmployerCreateResponseSchema,
    EmployerUpdateSchema,
)
from auth.v1.admin.services.auth_services import AuthService
from auth.v1.admin.dal.employer_dal import EmployerDAL
from models import Employer


class EmployerAppService:
    def __init__(self, employer_dal: EmployerDAL, auth_service: AuthService):
        self.employer_dal = employer_dal
        self.auth_service = auth_service

    async def service_get_employer_with_profile_by_id(self, id: int):
        existing_employer = await self.employer_dal.get_employer_with_profile(id)
        if not existing_employer:
            raise HTTPException(
                status_code=404, detail=f"Employer with id {id} not exists"
            )
        return existing_employer

    async def service_get_all_employers(self, status) -> List[Employer]:
        return await self.employer_dal.get_all_employers(status)

    async def service_create_employer(
        self, employer_data
    ) -> EmployerCreateResponseSchema:
        existing_employer = await self.employer_dal.get_employer_by_email(
            employer_data.email
        )
        if existing_employer:
            raise HTTPException(
                status_code=400, detail="Employer with this email already exists"
            )
        try:
            employer_data.password = self.auth_service.get_password_hash(
                employer_data.password
            )

            employer_orm = await self.employer_dal.create_employer(employer_data)
        except HTTPException as e:
            await self.employer_dal.db.rollback()
            raise HTTPException(
                status_code=500,
                detail=f"Error creating employer: {str(e)}",
            )
        return employer_orm
        # return EmployerCreateResponseSchema(
        #     id=employer_orm.id,
        #     email=employer_orm.email,
        #     is_active=employer_orm.is_active,
        #     profile=(
        #         EmployerProfileSchema.model_validate(employer_profile_orm)
        #         if employer_profile_orm
        #         else None
        #     ),
        # )

    async def service_update_employer(
        self, employer_id: int, employer_data: EmployerUpdateSchema
    ):
        existing_employer = await self.employer_dal.get_employer_by_id(employer_id)
        if not existing_employer:
            raise ValueError(f"Employer with id {employer_id} not found")

        # Отримати тільки передані поля
        update_data = employer_data.model_dump(exclude_unset=True)
        special_fields = {}

        if "email" in update_data:
            email_exists = await self.employer_dal.check_email_exists(
                update_data["email"], exclude_employer_id=employer_id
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
            await self.employer_dal.update_employer(employer_id, final_update_data)

        if profile_data:
            await self.employer_dal.update_employer_profile(employer_id, profile_data)

        return await self.employer_dal.get_employer_with_profile(employer_id)

    async def service_update_employer_status(self, employer_id, status: bool):
        return await self.employer_dal.update_employer_status(employer_id, status)

    async def service_get_employer_stats(self):
        """
        Получает статистику по работодателям.
        
        Returns:
            dict: Словарь со статистикой работодателей
        """
        stats = await self.employer_dal.get_stats()
        return stats

    async def service_delete_employer(self, employer_id: int) -> dict:
        """
        Алгоритм видалення користувача:
        1. Перевірити існування користувача
        2. Отримати інформацію про зв'язані дані (для логування)
        3. Видалити користувача (каскадне видалення спрацює автоматично)
        4. Повернути результат
        """

        # Крок 1: Перевірити існування користувача
        existing_employer = await self.employer_dal.get_employer_with_relations(
            employer_id
        )
        if not existing_employer:
            raise HTTPException(
                status_code=404, detail=f"Employer with id {id} not exists"
            )

        # Крок 2: Зібрати інформацію для логування
        deletion_info = {
            "employer_id": employer_id,
            "email": existing_employer.email,
            "had_profile": existing_employer.profile is not None,
        }

        # Крок 3: Видалити користувача
        was_deleted = await self.employer_dal.delete_employer(employer_id)

        if not was_deleted:
            raise RuntimeError(f"Failed to delete employer {employer_id}")

        # Крок 4: Повернути результат
        return {
            "message": f"Employer {employer_id} deleted successfully",
            "deleted_employer": {"id": employer_id, "email": deletion_info["email"]},
            "cascaded_deletions": {"profile": deletion_info["had_profile"]},
        }
