from typing import TypeVar, Generic, Type, Optional, List, Dict, Any
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

# Определяем типы для Generic
T = TypeVar('T')  # Основная модель (User, Student, Employer)
P = TypeVar('P')  # Профиль модели (UserProfile, StudentProfile, EmployerProfile)
C = TypeVar('C', bound=BaseModel)  # Схема создания
U = TypeVar('U', bound=BaseModel)  # Схема обновления

class GenericDAL(Generic[T, P, C, U]):
    """
    Generic DAL для работы с моделями, имеющими профили
    """
    def __init__(
        self, 
        db: AsyncSession, 
        model_class: Type[T],
        profile_class: Type[P],
        profile_relation_name: str
    ):
        self.db = db
        self.model_class = model_class
        self.profile_class = profile_class
        self.profile_relation_name = profile_relation_name

    async def get_by_id(self, id: int) -> Optional[T]:
        """Получить запись по ID"""
        stmt = select(self.model_class).where(self.model_class.id == id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[T]:
        """Получить запись по email"""
        stmt = select(self.model_class).where(self.model_class.email == email)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def check_email_exists(self, email: str, exclude_id: int = None) -> bool:
        """Проверить существование email"""
        stmt = select(self.model_class).where(self.model_class.email == email)
        if exclude_id:
            stmt = stmt.where(self.model_class.id != exclude_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none() is not None

    async def get_with_profile(self, id: int) -> Optional[T]:
        """Получить запись с профилем"""
        stmt = (
            select(self.model_class)
            .where(self.model_class.id == id)
            .options(selectinload(getattr(self.model_class, self.profile_relation_name)))
        )
        result = await self.db.execute(stmt)
        return result.unique().scalars().first()

    async def get_all(self, status: Optional[str] = None) -> List[T]:
        """Получить все записи"""
        stmt = select(self.model_class).options(
            selectinload(getattr(self.model_class, self.profile_relation_name))
        )
        
        if status == "active":
            stmt = stmt.where(self.model_class.is_active == True)
        elif status == "inactive":
            stmt = stmt.where(self.model_class.is_active == False)

        result = await self.db.execute(stmt)
        return result.unique().scalars().all()

    async def create(self, data: C) -> T:
        """Создать новую запись с профилем"""
        model_dict = data.model_dump(exclude={"profile"})
        new_model = self.model_class(**model_dict)

        if hasattr(data, "profile") and data.profile:
            profile_data = data.profile.model_dump()
            new_profile = self.profile_class(**profile_data)
            setattr(new_model, self.profile_relation_name, new_profile)

        self.db.add(new_model)
        await self.db.commit()
        await self.db.refresh(new_model)

        if hasattr(data, "profile") and data.profile:
            return await self.get_with_profile(new_model.id)

        return new_model

    async def update(self, id: int, data: U) -> Optional[T]:
        """Обновить запись"""
        stmt = (
            update(self.model_class)
            .where(self.model_class.id == id)
            .values(**data.model_dump(exclude_unset=True))
        )
        result = await self.db.execute(stmt)
        await self.db.commit()

        if result.rowcount == 0:
            return None

        return await self.get_by_id(id)

    async def update_profile(self, id: int, data: Dict[str, Any]) -> None:
        """Обновить профиль"""
        stmt = (
            update(self.profile_class)
            .where(getattr(self.profile_class, f"{self.model_class.__name__.lower()}_id") == id)
            .values(**data)
        )
        result = await self.db.execute(stmt)

        if result.rowcount == 0:
            new_profile = self.profile_class(
                **{f"{self.model_class.__name__.lower()}_id": id, **data}
            )
            self.db.add(new_profile)

        await self.db.commit()

    async def update_status(self, id: int, status: bool) -> Optional[T]:
        """Обновить статус"""
        try:
            stmt = (
                update(self.model_class)
                .where(self.model_class.id == id)
                .values(is_active=status)
            )
            result = await self.db.execute(stmt)

            if result.rowcount == 0:
                raise ValueError(f"Запись с ID {id} не найдена")

            await self.db.commit()
            return await self.get_by_id(id)

        except Exception as e:
            await self.db.rollback()
            raise ValueError(f"Ошибка при обновлении статуса: {str(e)}")

    async def delete(self, id: int) -> bool:
        """Удалить запись"""
        result = await self.db.execute(
            delete(self.model_class).where(self.model_class.id == id)
        )
        await self.db.commit()
        return result.rowcount > 0

    async def soft_delete(self, id: int) -> bool:
        """Мягкое удаление"""
        result = await self.db.execute(
            update(self.model_class)
            .where(self.model_class.id == id)
            .values(is_active=False)
        )
        await self.db.commit()
        return result.rowcount > 0 