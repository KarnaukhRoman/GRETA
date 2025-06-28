from typing import List

from fastapi import HTTPException


from auth.v1.admin.dal.admin_dal import AdminDAL
from auth.v1.admin.schemas.admin_schema import AdminCreate, AdminUpdate
from auth.v1.admin.services.auth_services import AuthService
from models import Admin


class AdminAppService:

    def __init__(self, admin_dal: AdminDAL, auth_service: AuthService):
        self.admin_dal = admin_dal
        self.auth_service = auth_service

    async def service_get_admin_by_id(self, admin_id: int):
        existing_admin = await self.admin_dal.get_by_id(admin_id)
        if not existing_admin:
            raise HTTPException(
                status_code=404, detail=f"Employer with id {admin_id} not exists"
            )
        return existing_admin

    async def service_get_all_admins(self, status) -> List[Admin]:
        return await self.admin_dal.get_all_admins(status)

    async def service_create_admin(self, data: AdminCreate):
        data.password = self.auth_service.get_password_hash(data.password)
        new_admin = await self.admin_dal.create(data)
        return new_admin

    async def service_update_admin(self, admin_id: int, data: AdminUpdate):
        admin = await self.admin_dal.get_by_id(admin_id)
        if not admin:
            raise HTTPException(
                status_code=404, detail=f"Employer with id {admin_id} not exists"
            )
        if data.password:
            data.password = self.auth_service.get_password_hash(data.password)
        admin_data = data.model_dump(exclude_unset=True)
        # new_data = data.model_dump()
        return await self.admin_dal.update(admin_id, admin_data)

    async def service_delete_admin(self, admin_id: int, token_data):
        # user_data = await self.auth_service.get_user_data_from_token(token)

        if not token_data.is_super_admin:
            raise HTTPException(
                status_code=403,
                detail="You do not have enough rights to perform this action. Super administrator status is required.",
            )
        delete_admin = await self.admin_dal.delete_admin(admin_id)
        return delete_admin

    async def service_get_admin_stats(self):
        """
        Получает статистику по администраторам.
        
        Returns:
            dict: Словарь со статистикой админов
        """
        stats = await self.admin_dal.get_stats()
        return stats

    async def service_refresh_token(self, refresh_token: str):
        pass

    async def update_refresh_token(self, user: Admin, refresh_token: str):
        user.refresh_token = refresh_token
        await self.db.commit()
