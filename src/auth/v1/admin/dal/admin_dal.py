from pydantic import EmailStr
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete

from auth.v1.admin.schemas.admin_schema import AdminCreate, AdminUpdate
from models import Admin

# from auth.v1.admin.schemas.admin import AdminCreate, AdminUpdate


class AdminDAL:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_by_email(self, email: EmailStr):
        stmt = select(Admin).where(Admin.email == email)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_admin_by_id(self, user_id: int):
        stmt = select(Admin).where(Admin.id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all_admins(self, status):
        stmt = select(Admin)
        if status == "active":
            stmt = stmt.where(Admin.is_active == True)
        elif status == "inactive":
            stmt = stmt.where(Admin.is_active == False)

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def create_admin(self, data: AdminCreate):
        new_admin = Admin(**data.model_dump())
        self.db.add(new_admin)
        await self.db.commit()
        await self.db.refresh(new_admin)
        return new_admin

    async def update_admin(self, admin_id: int, data: AdminUpdate):
        stmt = (
            update(Admin)
            .where(Admin.id == admin_id)
            .values(**data.model_dump(exclude_unset=True))
            # .returning(Admin)   MySQL does not support the RETURNING statement. This feature is available in PostgreSQL, but not in MySQL
        )
        result = await self.db.execute(stmt)
        await self.db.commit()

        if result.rowcount == 0:
            return None
        result = await self.db.execute(select(Admin).where(Admin.id == admin_id))
        return result.scalars().first()

    async def delete_admin(self, admin_id: int):
        delete_user = await self.get_admin_by_id(admin_id)
        if not delete_user:
            return None
        try:
            stmt = delete(Admin).where(Admin.id == admin_id)
            result = await self.db.execute(stmt)
            await self.db.commit()
            return delete_user
        except SQLAlchemyError as e:
            print(f"Error occurred: {e}")
            raise

    async def update_refresh_token(self, user: Admin, refresh_token: str):
        user.refresh_token = refresh_token
        await self.db.commit()
