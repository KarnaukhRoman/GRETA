from fastapi import HTTPException
from typing import TypeVar, Generic, Type, Optional

T = TypeVar("T")  # ORM-модель
DAL = TypeVar("DAL")  # DAL-класс
CreateSchema = TypeVar("CreateSchema")
UpdateSchema = TypeVar("UpdateSchema")

class GenericAppService(Generic[T, DAL, CreateSchema, UpdateSchema]):
    def __init__(self, dal: DAL, auth_service):
        self.dal = dal
        self.auth_service = auth_service

    async def get_with_profile_by_id(self, id: int):
        obj = await self.dal.get_with_profile(id)
        if not obj:
            raise HTTPException(status_code=404, detail=f"Object with id {id} not exists")
        return obj

    async def get_all(self, status) -> list[T]:
        return await self.dal.get_all(status)

    async def create(self, data: CreateSchema):
        existing = await self.dal.get_by_email(data.email)
        if existing:
            raise HTTPException(status_code=400, detail="Email already exists")
        data.password = self.auth_service.get_password_hash(data.password)
        return await self.dal.create(data)

    async def update(self, obj_id: int, data: UpdateSchema, profile_field: str):
        existing = await self.dal.get_by_id(obj_id)
        if not existing:
            raise HTTPException(status_code=404, detail=f"Object with id {obj_id} not found")

        update_data = data.model_dump(exclude_unset=True)
        special_fields = {}

        if "email" in update_data:
            email_exists = await self.dal.check_email_exists(
                update_data["email"], exclude_id=obj_id
            )
            if email_exists:
                raise HTTPException(status_code=400, detail="Email already exists")

        if "password" in update_data and update_data["password"] != "":
            special_fields["password"] = self.auth_service.get_password_hash(
                update_data["password"]
            )
            update_data.pop("password")

        final_update_data = {**update_data, **special_fields}
        profile_data = final_update_data.pop(profile_field, None)

        if final_update_data:
            await self.dal.update(obj_id, final_update_data)
        if profile_data:
            await self.dal.update_profile(obj_id, profile_data)

        return await self.dal.get_with_profile(obj_id)

    async def update_status(self, obj_id: int, status: bool):
        return await self.dal.update_status(obj_id, status)

    async def delete(self, obj_id: int, relation_method: str, id_field: str):
        existing = await getattr(self.dal, relation_method)(obj_id)
        if not existing:
            raise HTTPException(status_code=404, detail=f"Object with id {obj_id} not exists")

        deletion_info = {
            id_field: obj_id,
            "email": getattr(existing, "email", None),
            "had_profile": getattr(existing, "profile", None) is not None,
        }

        was_deleted = await self.dal.delete(obj_id)
        if not was_deleted:
            raise RuntimeError(f"Failed to delete object {obj_id}")

        return {
            "message": f"Object {obj_id} deleted successfully",
            "deleted": {"id": obj_id, "email": deletion_info["email"]},
            "cascaded_deletions": {"profile": deletion_info["had_profile"]},
        } 