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
from models import Student
from models import StudentProfile


class StudentDAL:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_student_by_id(self, student_id: int):
        """Отримати користувача за ID"""
        stmt = select(Student).where(Student.id == student_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def get_student_by_email(self, email: str):
        stmt = select(Student).where(Student.email == email)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def check_email_exists(self, email: str, exclude_student_id: int = None):
        """Перевірити чи існує email (виключаючи поточного користувача)"""
        stmt = select(Student).where(Student.email == email)
        if exclude_student_id:
            stmt = stmt.where(Student.id != exclude_student_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none() is not None

    async def get_student_with_profile(self, student_id: int):
        stmt = (
            select(Student)
            .where(Student.id == student_id)
            .options(
                selectinload(Student.student_profile)
            )  # завантажити пов’язаний профіль
        )
        result = await self.db.execute(stmt)
        return result.unique().scalars().first()

    async def get_student_with_relations(self, student_id: int):
        """Отримати користувача з усіма зв'язками для перевірки та логування"""
        result = await self.db.execute(
            select(Student)
            .options(selectinload(Student.student_profile))
            .where(Student.id == student_id)
        )
        return result.scalar_one_or_none()

    async def get_all_students(self, status):
        stmt = select(Student).options(selectinload(Student.student_profile))
        if status == "active":
            stmt = stmt.where(Student.is_active == True)
        elif status == "inactive":
            stmt = stmt.where(Student.is_active == False)

        result = await self.db.execute(stmt)
        return result.unique().scalars().all()

    async def create_student(self, student_data) -> Student:
        """
        Створює студента з профілем (без додаткового запиту)
        """
        student_dict = student_data.dict(exclude={"student_profile"})
        new_student = Student(**student_dict)

        # Створюємо профіль одразу, якщо є дані
        if student_data.profile:
            profile_data = student_data.profile.model_dump()
            new_profile = StudentProfile(**profile_data)
            # Встановлюємо зв'язок через relationship
            new_student.student_profile = new_profile

        self.db.add(new_student)
        await self.db.commit()
        await self.db.refresh(new_student)

        if student_data.profile:
            return await self.get_student_with_profile(new_student.id)

        return new_student

    async def create_student_profile(
        self, student_id: int, profile_data: dict
    ) -> StudentProfile:
        profile_data["student_id"] = student_id
        db_profile = StudentProfile(**profile_data)
        self.db.add(db_profile)
        await self.db.flush()
        return db_profile

    async def update_student(self, student_id: int, data: dict):
        """Оновити основні дані користувача"""
        stmt = update(Student).where(Student.id == student_id).values(**data)
        await self.db.execute(stmt)
        await self.db.commit()

    async def update_student_profile(self, student_id: int, data: dict):
        """Оновити профіль користувача"""
        # Припускаємо, що профіль має зв'язок з користувачем через user_id
        stmt = (
            update(StudentProfile)
            .where(StudentProfile.student_id == student_id)
            .values(**data)
        )
        result = await self.db.execute(stmt)

        # Якщо профіль не існує, створити новий
        if result.rowcount == 0:
            new_profile = StudentProfile(student_id=student_id, **data)
            self.db.add(new_profile)

        await self.db.commit()

    async def update_student_status(self, student_id: int, status):
        try:
            # Використовуємо UPDATE з перевіркою існування
            stmt = (
                update(Student).where(Student.id == student_id).values(is_active=status)
            )
            result = await self.db.execute(stmt)

            if result.rowcount == 0:
                raise ValueError(f"Користувач з ID {student_id} не знайдений")

            await self.db.commit()

            # Повертаємо оновленого користувача
            updated_user = await self.get_student_by_id(student_id)
            return updated_user

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise ValueError(f"Помилка при оновленні статусу: {str(e)}")

    async def delete_student(self, student_id: int) -> bool:
        """
        Видалити користувача
        Каскадне видалення спрацює автоматично
        """
        result = await self.db.execute(delete(Student).where(Student.id == student_id))

        await self.db.commit()

        # Повертає True якщо користувач був видалений
        return result.rowcount > 0

    async def soft_delete_student(self, student_id: int) -> bool:
        """
        М'яке видалення - деактивація користувача
        """
        result = await self.db.execute(
            update(Student).where(Student.id == student_id).values(is_active=False)
        )

        await self.db.commit()
        return result.rowcount > 0
