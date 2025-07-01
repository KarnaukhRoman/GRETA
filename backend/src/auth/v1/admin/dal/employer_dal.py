from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from dal.generic_dal import GenericDAL
from models import Employer, EmployerProfile
from auth.v1.admin.schemas.employer_schema import (
    EmployerCreateSchema,
    EmployerUpdateSchema,
)


class EmployerDAL(
    GenericDAL[Employer, EmployerProfile, EmployerCreateSchema, EmployerUpdateSchema]
):
    def __init__(self, db: AsyncSession):
        super().__init__(
            db=db,
            model_class=Employer,
            profile_class=EmployerProfile,
            profile_relation_name="profile",
        )

    async def get_employer_by_email(self, email: str):
        """Get employer by email"""
        return await self.get_by_email(email)

    async def get_employer_by_id(self, employer_id: int):
        """Get employer by ID"""
        return await self.get_by_id(employer_id)

    async def get_employer_with_profile(self, employer_id: int):
        """Get employer with profile"""
        return await self.get_with_profile(employer_id)

    async def get_employer_with_relations(self, employer_id: int):
        """Get employer with all relations for checking and logging"""
        stmt = (
            select(Employer)
            .where(Employer.id == employer_id)
            .options(selectinload(Employer.profile))
        )
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def check_email_exists(self, email: str, exclude_employer_id: int = None):
        """Check if email exists (excluding current employer)"""
        return await self.check_email(email, exclude_employer_id)

    async def get_all_employers(self, status):
        """Get all employers with status filtering"""
        return await self.get_all(status)

    async def create_employer(self, employer_data):
        """Create new employer"""
        return await self.create(employer_data)

    async def update_employer(self, employer_id: int, data: dict):
        """Update employer"""
        return await self.update(employer_id, data)

    async def update_employer_profile(self, employer_id: int, data: dict):
        """Update employer profile"""
        return await self.update_profile(employer_id, data)

    async def update_employer_status(self, employer_id: int, status: bool):
        """Update employer status"""
        return await self.update_status(employer_id, status)

    async def delete_employer(self, employer_id: int):
        """Delete employer"""
        return await self.delete(employer_id)

    async def get_stats(self):
        """
        Получает статистику по работодателям.
        
        Возвращает количество активных, неактивных и общее количество
        работодателей в системе.
        
        Returns:
            dict: Словарь со статистикой работодателей
        """
        # Общее количество работодателей
        total_result = await self.db.execute(select(func.count(Employer.id)))
        total_count = total_result.scalar()

        # Активные работодатели
        active_result = await self.db.execute(
            select(func.count(Employer.id)).where(Employer.is_active == True)
        )
        active_count = active_result.scalar()

        # Неактивные работодатели
        inactive_count = total_count - active_count

        return {
            "total": total_count,
            "active": active_count,
            "inactive": inactive_count
        }
