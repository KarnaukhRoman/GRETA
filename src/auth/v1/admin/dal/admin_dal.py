from typing import Optional

from sqlalchemy import update, delete
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from dal.generic_refresh_token_dal import GenericRefreshTokenDAL
from models import Admin
from models import AdminRefreshToken


class AdminDAL:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.refresh_tokens = GenericRefreshTokenDAL[AdminRefreshToken](
            db, AdminRefreshToken
        )

    async def get_admin_by_id(self, admin_id: int):
        """Отримати адміна за ID"""
        stmt = select(Admin).where(Admin.id == admin_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def get_admin_by_email(self, email: str):
        stmt = select(Admin).where(Admin.email == email)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def check_email_exists(self, email: str, exclude_admin_id: int = None):
        """Перевірити чи існує email (виключаючи поточного адміна)"""
        stmt = select(Admin).where(Admin.email == email)
        if exclude_admin_id:
            stmt = stmt.where(Admin.id != exclude_admin_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none() is not None

    async def get_admin_with_relations(self, admin_id: int):
        """Отримати адміна з усіма зв'язками для перевірки та логування"""
        result = await self.db.execute(
            select(Admin)
            .options(selectinload(Admin.refresh_tokens))
            .where(Admin.id == admin_id)
        )
        return result.scalar_one_or_none()

    async def get_all_admins(self, status):
        stmt = select(Admin).options(selectinload(Admin.refresh_tokens))
        if status == "active":
            stmt = stmt.where(Admin.is_active == True)
        elif status == "inactive":
            stmt = stmt.where(Admin.is_active == False)

        result = await self.db.execute(stmt)
        return result.unique().scalars().all()

    async def create_admin(self, admin_data) -> Admin:
        admin_dict = admin_data.dict()
        new_admin = Admin(**admin_dict)
        self.db.add(new_admin)
        await self.db.commit()
        await self.db.refresh(new_admin)
        return new_admin

    async def update_admin(self, admin_id: int, data: dict):
        """Оновити дані адміна"""
        stmt = update(Admin).where(Admin.id == admin_id).values(**data)
        await self.db.execute(stmt)
        await self.db.commit()

    async def update_admin_status(self, admin_id: int, status):
        try:
            stmt = update(Admin).where(Admin.id == admin_id).values(is_active=status)
            result = await self.db.execute(stmt)

            if result.rowcount == 0:
                raise ValueError(f"Адмін з ID {admin_id} не знайдений")

            await self.db.commit()

            updated_admin = await self.get_admin_by_id(admin_id)
            return updated_admin

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise ValueError(f"Помилка при оновленні статусу: {str(e)}")

    async def delete_admin(self, admin_id: int) -> bool:
        """
        Видалити адміна
        Каскадне видалення спрацює автоматично
        """
        result = await self.db.execute(delete(Admin).where(Admin.id == admin_id))
        await self.db.commit()
        return result.rowcount > 0

    async def soft_delete_admin(self, admin_id: int) -> bool:
        """
        М'яке видалення - деактивація адміна
        """
        result = await self.db.execute(
            update(Admin).where(Admin.id == admin_id).values(is_active=False)
        )
        await self.db.commit()
        return result.rowcount > 0

    async def update_refresh_token(self, admin_id: int, token_hash: str, expires_at):
        """Оновити refresh токен для адміна"""
        new_token = AdminRefreshToken(
            admin_id=admin_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.db.add(new_token)
        await self.db.commit()
        return new_token
