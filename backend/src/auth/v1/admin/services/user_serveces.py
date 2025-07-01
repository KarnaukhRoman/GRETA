from typing import List

from fastapi import HTTPException

from auth.v1.admin.schemas.user_schema import (
    UserUpdateSchema,
)
from auth.v1.admin.services.auth_services import AuthService
from auth.v1.admin.dal.user_dal import UserDAL
from models import User


class UserAppService:
    def __init__(self, user_dal: UserDAL, auth_service: AuthService):
        self.user_dal = user_dal
        self.auth_service = auth_service

    async def service_get_user_with_profile_by_id(self, id: int):
        existing_user = await self.user_dal.get_user_with_profile(id)
        if not existing_user:
            raise HTTPException(status_code=404, detail=f"User with id {id} not exists")
        return existing_user

    async def service_get_all_users(self, status) -> List[User]:
        return await self.user_dal.get_all_users(status)

    async def service_create_user(self, user_data):
        existing_user = await self.user_dal.get_user_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=400, detail="User with this email already exists"
            )
        try:
            user_data.password = self.auth_service.get_password_hash(user_data.password)

            user_orm = await self.user_dal.create_user(user_data)
        except HTTPException as e:
            await self.user_dal.db.rollback()
            raise HTTPException(
                status_code=500,
                detail=f"Error creating user: {str(e)}",
            )
        # return UserCreateResponseSchema(
        #     id=user_orm.id,
        #     email=user_orm.email,
        #     is_active=user_orm.is_active,
        #     profile=(
        #         UserProfileSchema.model_validate(user_profile_orm)
        #         if user_profile_orm
        #         else None
        #     ),
        # )
        return user_orm

    async def service_update_user(self, user_id: int, user_data: UserUpdateSchema):
        existing_user = await self.user_dal.get_user_by_id(user_id)
        if not existing_user:
            raise ValueError(f"User with id {user_id} not found")

        # Отримати тільки передані поля
        update_data = user_data.model_dump(exclude_unset=True)
        special_fields = {}

        if "email" in update_data:
            email_exists = await self.user_dal.check_email_exists(
                update_data["email"], exclude_user_id=user_id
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
            await self.user_dal.update_user(user_id, final_update_data)

        if profile_data:
            await self.user_dal.update_user_profile(user_id, profile_data)

        return await self.user_dal.get_user_with_profile(user_id)

    async def service_update_user_status(self, user_id, status: bool):
        return await self.user_dal.update_user_status(user_id, status)

    async def service_get_user_stats(self):
        """
        Получает статистику по пользователям.
        
        Returns:
            dict: Словарь со статистикой пользователей
        """
        stats = await self.user_dal.get_stats()
        return stats

    async def service_delete_user(self, user_id: int) -> dict:
        """
        Алгоритм видалення користувача:
        1. Перевірити існування користувача
        2. Отримати інформацію про зв'язані дані (для логування)
        3. Видалити користувача (каскадне видалення спрацює автоматично)
        4. Повернути результат
        """

        # Крок 1: Перевірити існування користувача
        existing_user = await self.user_dal.get_user_with_relations(user_id)
        if not existing_user:
            raise HTTPException(status_code=404, detail=f"User with id {id} not exists")

        # Крок 2: Зібрати інформацію для логування
        deletion_info = {
            "user_id": user_id,
            "email": existing_user.email,
            "had_profile": existing_user.profile is not None,
            "roles_count": (
                len(existing_user.user_roles) if existing_user.user_roles else 0
            ),
        }

        # Крок 3: Видалити користувача
        was_deleted = await self.user_dal.delete_user(user_id)

        if not was_deleted:
            raise RuntimeError(f"Failed to delete user {user_id}")

        # Крок 4: Повернути результат
        return {
            "message": f"User {user_id} deleted successfully",
            "deleted_user": {"id": user_id, "email": deletion_info["email"]},
            "cascaded_deletions": {
                "profile": deletion_info["had_profile"],
                "roles": deletion_info["roles_count"],
            },
        }
