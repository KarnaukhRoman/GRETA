from typing import Optional

from sqlalchemy import update, delete
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from auth.v1.admin.schemas.user_schema import (
    UserProfileSchema,
    UserSchema,
)
from models import Employer
from models import EmployerProfile


class EmployerDAL:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_employer_by_id(self, employer_id: int):
        """Отримати користувача за ID"""
        stmt = select(Employer).where(Employer.id == employer_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def get_employer_by_email(self, email: str):
        stmt = select(Employer).where(Employer.email == email)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def check_email_exists(self, email: str, exclude_employer_id: int = None):
        """Перевірити чи існує email (виключаючи поточного користувача)"""
        stmt = select(Employer).where(Employer.email == email)
        if exclude_employer_id:
            stmt = stmt.where(Employer.id != exclude_employer_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none() is not None

    async def get_employer_with_profile(self, employer_id: int):
        stmt = (
            select(Employer)
            .where(Employer.id == employer_id)
            .options(
                selectinload(Employer.employer_profile)
            )  # завантажити пов’язаний профіль
        )
        result = await self.db.execute(stmt)
        return result.unique().scalars().first()

    async def get_employer_with_relations(self, employer_id: int):
        """Отримати користувача з усіма зв'язками для перевірки та логування"""
        result = await self.db.execute(
            select(Employer)
            .options(selectinload(Employer.employer_profile))
            .where(Employer.id == employer_id)
        )
        return result.scalar_one_or_none()

    async def get_all_employers(self, status):
        stmt = select(Employer).options(selectinload(Employer.employer_profile))
        if status == "active":
            stmt = stmt.where(Employer.is_active == True)
        elif status == "inactive":
            stmt = stmt.where(Employer.is_active == False)

        result = await self.db.execute(stmt)
        return result.unique().scalars().all()

    async def create_employer(self, employer_data) -> Employer:
        """
        Створює студента з профілем (без додаткового запиту)
        """
        employer_dict = employer_data.dict(exclude={"employer_profile"})
        new_employer = Employer(**employer_dict)

        # Створюємо профіль одразу, якщо є дані
        if employer_data.profile:
            profile_data = employer_data.profile.model_dump()
            new_profile = EmployerProfile(**profile_data)
            # Встановлюємо зв'язок через relationship
            new_employer.employer_profile = new_profile

        self.db.add(new_employer)
        await self.db.commit()
        await self.db.refresh(new_employer)

        if employer_data.profile:
            return await self.get_employer_with_profile(new_employer.id)

        return new_employer

    async def create_employer_profile(
        self, employer_id: int, profile_data: dict
    ) -> EmployerProfile:
        profile_data["employer_id"] = employer_id
        db_profile = EmployerProfile(**profile_data)
        self.db.add(db_profile)
        await self.db.flush()
        return db_profile

    async def update_employer(self, employer_id: int, data: dict):
        """Оновити основні дані користувача"""
        stmt = update(Employer).where(Employer.id == employer_id).values(**data)
        await self.db.execute(stmt)
        await self.db.commit()

    async def update_employer_profile(self, employer_id: int, data: dict):
        """Оновити профіль користувача"""
        # Припускаємо, що профіль має зв'язок з користувачем через user_id
        stmt = (
            update(EmployerProfile)
            .where(EmployerProfile.employer_id == employer_id)
            .values(**data)
        )
        result = await self.db.execute(stmt)

        # Якщо профіль не існує, створити новий
        if result.rowcount == 0:
            new_profile = EmployerProfile(employer_id=employer_id, **data)
            self.db.add(new_profile)

        await self.db.commit()

    async def update_employer_status(self, employer_id: int, status):
        try:
            # Використовуємо UPDATE з перевіркою існування
            stmt = (
                update(Employer)
                .where(Employer.id == employer_id)
                .values(is_active=status)
            )
            result = await self.db.execute(stmt)

            if result.rowcount == 0:
                raise ValueError(f"Користувач з ID {employer_id} не знайдений")

            await self.db.commit()

            # Повертаємо оновленого користувача
            updated_user = await self.get_employer_by_id(employer_id)
            return updated_user

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise ValueError(f"Помилка при оновленні статусу: {str(e)}")

    async def delete_employer(self, employer_id: int) -> bool:
        """
        Видалити користувача
        Каскадне видалення спрацює автоматично
        """
        result = await self.db.execute(
            delete(Employer).where(Employer.id == employer_id)
        )

        await self.db.commit()

        # Повертає True якщо користувач був видалений
        return result.rowcount > 0

    async def soft_delete_employer(self, employer_id: int) -> bool:
        """
        М'яке видалення - деактивація користувача
        """
        result = await self.db.execute(
            update(Employer).where(Employer.id == employer_id).values(is_active=False)
        )

        await self.db.commit()
        return result.rowcount > 0
