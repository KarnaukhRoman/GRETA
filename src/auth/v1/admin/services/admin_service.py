from typing import List

from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import EmailStr
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete

from auth.v1.admin.dal.admin_dal import AdminDAL
from auth.v1.admin.schemas.admin_schema import AdminCreate, AdminUpdate
from auth.v1.admin.services.auth_services import AuthService
from models import Admin


# from auth.v1.admin.schemas.admin import AdminCreate, AdminUpdate
# class AdminAppService:
#     oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
#
#     def __init__(self, admin_dal: AdminDAL, auth_service: AuthService):
#         self.admin_dal = admin_dal
#         self.auth_service = auth_service


class AdminAppService:

    def __init__(self, admin_dal: AdminDAL, auth_service: AuthService):
        self.admin_dal = admin_dal
        self.auth_service = auth_service

    async def service_get_admin_by_id(self, id: int):
        existing_admin = await self.admin_dal.get_admin_by_id(id)
        if not existing_admin:
            raise HTTPException(
                status_code=404, detail=f"Employer with id {id} not exists"
            )
        return existing_admin

    async def service_get_all_admins(self, status) -> List[Admin]:
        return await self.admin_dal.get_all_admins(status)

    # async def get_user_by_email(self, email: EmailStr):
    #     stmt = select(Admin).where(Admin.email == email)
    #     result = await self.db.execute(stmt)
    #     return result.scalar_one_or_none()
    #
    # async def get_user_by_id(self, user_id: int):
    #     stmt = select(Admin).where(Admin.id == user_id)
    #     result = await self.db.execute(stmt)
    #     return result.scalar_one_or_none()
    #
    # async def get_all_users(self):
    #     stmt = select(Admin)
    #     result = await self.db.execute(stmt)
    #     return result.scalars().all()

    async def service_create_admin(self, data: AdminCreate):
        data.password = self.auth_service.get_password_hash(data.password)
        new_admin = await self.admin_dal.create_admin(data)
        return new_admin

    async def service_update_admin(self, admin_id: int, data: AdminUpdate):
        admin = await self.admin_dal.get_admin_by_id(admin_id)
        if not admin:
            raise HTTPException(
                status_code=404, detail=f"Employer with id {admin_id} not exists"
            )
        if data.password:
            data.password = self.auth_service.get_password_hash(data.password)

        # new_data = data.model_dump()
        return await self.admin_dal.update_admin(admin_id, data)

    async def service_delete_admin(self, admin_id: int, token_data):
        # user_data = await self.auth_service.get_user_data_from_token(token)

        if not token_data.is_super_admin:
            raise HTTPException(
                status_code=403,
                detail="You do not have enough rights to perform this action. Super administrator status is required.",
            )
        delete_admin = await self.admin_dal.delete_admin(admin_id)
        return delete_admin

    async def update_refresh_token(self, user: Admin, refresh_token: str):
        user.refresh_token = refresh_token
        await self.db.commit()
