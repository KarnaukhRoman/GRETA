from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import func

from models import Student, StudentProfile
from models.students import StudentRefreshToken
from dal.generic_dal import GenericDAL
from dal.generic_refresh_token_dal import GenericRefreshTokenDAL
from auth.v1.admin.schemas.student_schema import (
    StudentCreateSchema,
    StudentUpdateSchema,
)


class StudentDAL(
    GenericDAL[Student, StudentProfile, StudentCreateSchema, StudentUpdateSchema]
):
    def __init__(self, db: AsyncSession):
        super().__init__(
            db=db,
            model_class=Student,
            profile_class=StudentProfile,
            profile_relation_name="profile",
        )
        self.refresh_tokens = GenericRefreshTokenDAL[StudentRefreshToken](
            db, StudentRefreshToken, user_id_field="student_id"
        )

    async def get_student_by_id(self, student_id):
        return await self.get_by_id(student_id)

    async def get_student_by_email(self, email: str):
        return await self.get_by_email(email)

    async def check_email_exists(self, email: str, exclude_student_id: int = None):
        return await self.check_email(email, exclude_student_id)

    async def get_student_with_profile(self, student_id: int):
        return await self.get_with_profile(student_id)

    async def get_student_with_relations(self, student_id: int):
        result = await self.db.execute(
            select(Student)
            .options(
                selectinload(Student.profile), selectinload(Student.refresh_tokens)
            )
            .where(Student.id == student_id)
        )
        return result.scalar_one_or_none()

    async def get_all_students(self, status):
        return await self.get_all(status)

    async def create_student(self, student_data):
        return await self.create(student_data)

    async def update_student(self, student_id: int, data: dict):
        return await self.update(student_id, data)

    async def update_student_profile(self, student_id: int, data: dict):
        return await self.update_profile(student_id, data)

    async def update_student_status(self, student_id: int, status: bool):
        return await self.update_status(student_id, status)

    async def delete_student(self, student_id: int) -> bool:
        return await self.delete(student_id)

    async def soft_delete_student(self, student_id: int) -> bool:
        return await self.update_status(student_id, False) is not None

    async def get_stats(self):
        total_result = await self.db.execute(select(func.count(Student.id)))
        total_count = total_result.scalar()

        active_result = await self.db.execute(
            select(func.count(Student.id)).where(Student.is_active == True)
        )
        active_count = active_result.scalar()

        inactive_count = total_count - active_count

        return {
            "total": total_count,
            "active": active_count,
            "inactive": inactive_count,
        }
