from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from dal.generic_refresh_token_dal import GenericRefreshTokenDAL
from dal.generic_dal import GenericDAL
from models import User, UserProfile, UserRefreshToken
from auth.v1.admin.schemas.user_schema import (
    UserCreateSchema,
    UserUpdateSchema,
)


class UserDAL(GenericDAL[User, UserProfile, UserCreateSchema, UserUpdateSchema]):

    def __init__(self, db: AsyncSession):
        super().__init__(
            db=db,
            model_class=User,
            profile_class=UserProfile,
            profile_relation_name="profile",
        )
        self.refresh_tokens = GenericRefreshTokenDAL[UserRefreshToken](
            db, UserRefreshToken, user_id_field="user_id"
        )

    async def get_user_by_id(self, user_id):
        return await self.get_by_id(user_id)

    async def get_user_by_email(self, email: str):
        return await self.get_by_email(email)

    async def check_email_exists(self, email: str, exclude_user_id: int = None):
        return await self.check_email(email, exclude_user_id)

    async def get_user_with_profile(self, user_id: int):
        return await self.get_with_profile(user_id)

    async def get_user_with_relations(self, user_id: int):
        result = await self.db.execute(
            select(User)
            .options(
                selectinload(User.profile),
                selectinload(User.user_roles),
                selectinload(User.refresh_tokens),
            )
            .where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_all_users(self, status):
        return await self.get_all(status)

    async def create_user(self, user_data):
        return await self.create(user_data)

    async def update_user(self, user_id: int, data: dict):
        return await self.update(user_id, data)

    async def update_user_profile(self, user_id: int, data: dict):
        return await self.update_profile(user_id, data)

    async def update_user_status(self, user_id: int, status: bool):
        return await self.update_status(user_id, status)

    async def delete_user(self, user_id: int) -> bool:
        return await self.delete(user_id)

    async def soft_delete_user(self, user_id: int) -> bool:
        return await self.update_status(user_id, False) is not None

    async def get_stats(self):
        total_result = await self.db.execute(select(func.count(User.id)))
        total_count = total_result.scalar()

        active_result = await self.db.execute(
            select(func.count(User.id)).where(User.is_active == True)
        )
        active_count = active_result.scalar()

        inactive_count = total_count - active_count

        return {
            "total": total_count,
            "active": active_count,
            "inactive": inactive_count,
        }
