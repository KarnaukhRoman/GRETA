from typing import Optional

from sqlalchemy import update, delete
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from dal.generic_refresh_token_dal import GenericRefreshTokenDAL
from dal.generic_dal import GenericDAL
from models import Admin
from models import AdminRefreshToken
from auth.v1.admin.schemas.admin_schema import AdminCreate, AdminUpdate


class AdminDAL(GenericDAL[Admin, None, AdminCreate, AdminUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(
            db=db,
            model_class=Admin,
            profile_class=None,  # У админа нет отдельного профиля
            profile_relation_name=None
        )
        self.refresh_tokens = GenericRefreshTokenDAL[AdminRefreshToken](
            db, AdminRefreshToken, user_id_field="admin_id"
        )

    async def get_admin_by_email(self, email: str):
        """Получить админа по email"""
        return await self.get_by_field("email", email)

    async def check_email_exists(self, email: str, exclude_admin_id: int = None):
        """Проверить существует ли email (исключая текущего админа)"""
        stmt = select(Admin).where(Admin.email == email)
        if exclude_admin_id:
            stmt = stmt.where(Admin.id != exclude_admin_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none() is not None

    async def get_admin_with_relations(self, admin_id: int):
        """Получить админа со всеми связями для проверки и логирования"""
        result = await self.db.execute(
            select(Admin)
            .options(selectinload(Admin.refresh_tokens))
            .where(Admin.id == admin_id)
        )
        return result.scalar_one_or_none()

    async def get_all_admins(self, status):
        """Получить всех админов с фильтрацией по статусу"""
        stmt = select(Admin).options(selectinload(Admin.refresh_tokens))
        if status == "active":
            stmt = stmt.where(Admin.is_active == True)
        elif status == "inactive":
            stmt = stmt.where(Admin.is_active == False)

        result = await self.db.execute(stmt)
        return result.unique().scalars().all()

    async def update_refresh_token(self, admin_id: int, token_hash: str, expires_at):
        """Обновить refresh токен для админа"""
        new_token = AdminRefreshToken(
            admin_id=admin_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.db.add(new_token)
        await self.db.commit()
        return new_token
