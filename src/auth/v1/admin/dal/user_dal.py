from typing import Optional

from sqlalchemy import update, delete, func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from auth.v1.admin.schemas.user_schema import (
    UserProfileSchema,
    UserSchema,
    UserCreateSchema,
    UserUpdateSchema,
)
from models import User
from models import UserProfile


class UserDAL:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_by_id(self, user_id: int):
        """Отримати користувача за ID"""
        stmt = select(User).where(User.id == user_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def get_user_by_email(self, email: str):
        stmt = select(User).where(User.email == email)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def check_email_exists(self, email: str, exclude_user_id: int = None):
        """Перевірити чи існує email (виключаючи поточного користувача)"""
        stmt = select(User).where(User.email == email)
        if exclude_user_id:
            stmt = stmt.where(User.id != exclude_user_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none() is not None

    async def get_user_with_profile(self, user_id: int):
        stmt = (
            select(User)
            .where(User.id == user_id)
            .options(selectinload(User.profile))  # завантажити пов'язаний профіль
        )
        result = await self.db.execute(stmt)
        return result.unique().scalars().first()

    async def get_user_with_relations(self, user_id: int):
        """Отримати користувача з усіма зв'язками для перевірки та логування"""
        result = await self.db.execute(
            select(User)
            .options(selectinload(User.profile), selectinload(User.user_roles))
            .where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_all_users(self, status):
        stmt = select(User).options(
            selectinload(User.profile), selectinload(User.user_roles)
        )
        if status == "active":
            stmt = stmt.where(User.is_active == True)
        elif status == "inactive":
            stmt = stmt.where(User.is_active == False)

        result = await self.db.execute(stmt)
        return result.unique().scalars().all()

    async def get_stats(self):
        """
        Получает статистику по пользователям.
        
        Возвращает количество активных, неактивных и общее количество
        пользователей в системе.
        
        Returns:
            dict: Словарь со статистикой пользователей
        """
        # Общее количество пользователей
        total_result = await self.db.execute(select(func.count(User.id)))
        total_count = total_result.scalar()

        # Активные пользователи
        active_result = await self.db.execute(
            select(func.count(User.id)).where(User.is_active == True)
        )
        active_count = active_result.scalar()

        # Неактивные пользователи
        inactive_count = total_count - active_count

        return {
            "total": total_count,
            "active": active_count,
            "inactive": inactive_count
        }

    async def create_user(self, user_data) -> User:
        user_dict = user_data.dict(exclude={"profile"})
        new_user = User(**user_dict)
        # Створюємо користувача
        self.db.add(new_user)
        await self.db.flush()

        # Створюємо профіль якщо є дані
        new_profile = None
        if user_data.profile:
            profile_data = user_data.profile.model_dump()
            new_profile = UserProfile(user_id=new_user.id, **profile_data)
            self.db.add(new_profile)

        await self.db.commit()
        await self.db.refresh(new_user)

        if user_data.profile:
            new_user = await self.get_user_with_profile(new_user.id)

        return new_user

    async def create_user_profile(
        self, user_id: int, profile_data: dict
    ) -> UserProfile:
        profile_data["user_id"] = user_id
        db_profile = UserProfile(**profile_data)
        self.db.add(db_profile)
        await self.db.flush()
        return db_profile

    async def update_user(self, user_id: int, data: dict):
        """Оновити основні дані користувача"""
        stmt = update(User).where(User.id == user_id).values(**data)
        await self.db.execute(stmt)
        await self.db.commit()

    async def update_user_profile(self, user_id: int, data: dict):
        """Оновити профіль користувача"""
        # Припускаємо, що профіль має зв'язок з користувачем через user_id
        stmt = update(UserProfile).where(UserProfile.user_id == user_id).values(**data)
        result = await self.db.execute(stmt)

        # Якщо профіль не існує, створити новий
        if result.rowcount == 0:
            new_profile = UserProfile(user_id=user_id, **data)
            self.db.add(new_profile)

        await self.db.commit()

    async def update_user_status(self, user_id: int, status):
        try:
            # Використовуємо UPDATE з перевіркою існування
            stmt = update(User).where(User.id == user_id).values(is_active=status)
            result = await self.db.execute(stmt)

            if result.rowcount == 0:
                raise ValueError(f"Користувач з ID {user_id} не знайдений")

            await self.db.commit()

            # Повертаємо оновленого користувача
            updated_user = await self.get_user_by_id(user_id)
            return updated_user

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise ValueError(f"Помилка при оновленні статусу: {str(e)}")

    async def delete_user(self, user_id: int) -> bool:
        """
        Видалити користувача
        Каскадне видалення спрацює автоматично
        """
        result = await self.db.execute(delete(User).where(User.id == user_id))

        await self.db.commit()

        # Повертає True якщо користувач був видалений
        return result.rowcount > 0

    async def soft_delete_user(self, user_id: int) -> bool:
        """
        М'яке видалення - деактивація користувача
        """
        result = await self.db.execute(
            update(User).where(User.id == user_id).values(is_active=False)
        )

        await self.db.commit()
        return result.rowcount > 0
