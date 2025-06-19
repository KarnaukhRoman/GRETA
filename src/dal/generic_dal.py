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
    Универсальный Data Access Layer для работы с моделями, имеющими профили.
    
    Предоставляет базовый CRUD функционал для моделей с профилями.
    Использует дженерики для типобезопасности и может работать с любыми
    моделями, которые имеют связанные профили.
    
    Attributes:
        db: Асинхронная сессия базы данных
        model_class: Класс основной модели
        profile_class: Класс профиля модели
        profile_relation_name: Имя связи с профилем
    """
    
    def __init__(
        self, 
        db: AsyncSession, 
        model_class: Type[T],
        profile_class: Type[P],
        profile_relation_name: str
    ):
        """
        Инициализирует GenericDAL.
        
        Args:
            db: Асинхронная сессия базы данных
            model_class: Класс основной модели
            profile_class: Класс профиля модели
            profile_relation_name: Имя связи с профилем
        """
        self.db = db
        self.model_class = model_class
        self.profile_class = profile_class
        self.profile_relation_name = profile_relation_name

    async def get_by_id(self, id: int) -> Optional[T]:
        """
        Получает запись по ID.
        
        Args:
            id: ID записи для поиска
            
        Returns:
            T: Объект модели или None если не найден
        """
        stmt = select(self.model_class).where(self.model_class.id == id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[T]:
        """
        Получает запись по email адресу.
        
        Args:
            email: Email адрес для поиска
            
        Returns:
            T: Объект модели или None если не найден
        """
        stmt = select(self.model_class).where(self.model_class.email == email)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def check_email_exists(self, email: str, exclude_id: int = None) -> bool:
        """
        Проверяет существование email адреса в системе.
        
        Полезно при создании/обновлении записей для проверки
        уникальности email. Позволяет исключить текущую запись
        при обновлении данных.
        
        Args:
            email: Email адрес для проверки
            exclude_id: ID записи, которая исключается из проверки
                        (используется при обновлении данных)
                        
        Returns:
            bool: True если email существует, False если нет
        """
        stmt = select(self.model_class).where(self.model_class.email == email)
        if exclude_id:
            stmt = stmt.where(self.model_class.id != exclude_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none() is not None

    async def get_with_profile(self, id: int) -> Optional[T]:
        """
        Получает запись вместе с профилем.
        
        Загружает основную модель и связанный с ней профиль
        в одном запросе для оптимизации.
        
        Args:
            id: ID записи
            
        Returns:
            T: Объект модели с загруженным профилем или None
        """
        stmt = (
            select(self.model_class)
            .where(self.model_class.id == id)
            .options(selectinload(getattr(self.model_class, self.profile_relation_name)))
        )
        result = await self.db.execute(stmt)
        return result.unique().scalars().first()

    async def get_all(self, status: Optional[str] = None) -> List[T]:
        """
        Получает список всех записей с фильтрацией по статусу.
        
        Загружает записи вместе с их профилями и может
        фильтровать по статусу активности.
        
        Args:
            status: Статус для фильтрации ("active", "inactive" или None для всех)
                   
        Returns:
            List[T]: Список объектов модели с загруженными профилями
        """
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
        """
        Создает новую запись с профилем.
        
        Создает основную модель и связанный с ней профиль
        в одной транзакции. Поддерживает создание как с профилем,
        так и без него.
        
        Args:
            data: Pydantic модель с данными для создания
                  (может содержать поле profile)
                  
        Returns:
            T: Созданный объект модели с профилем (если был создан)
        """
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
        """
        Обновляет запись по ID.
        
        Обновляет только те поля, которые переданы в схеме
        (исключая unset поля).
        
        Args:
            id: ID записи для обновления
            data: Pydantic модель с данными для обновления
            
        Returns:
            T: Обновленный объект модели или None если не найден
        """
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
        """
        Обновляет профиль записи.
        
        Если профиль существует - обновляет его.
        Если профиля нет - создает новый.
        
        Args:
            id: ID основной записи
            data: Словарь с данными для обновления профиля
        """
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
        """
        Обновляет статус активности записи.
        
        Args:
            id: ID записи для обновления
            status: Новый статус активности (True/False)
            
        Returns:
            T: Обновленный объект модели или None если не найден
            
        Raises:
            ValueError: Если запись не найдена или произошла ошибка
        """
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
        """
        Удаляет запись из базы данных.
        
        Выполняет физическое удаление записи и всех связанных данных
        (включая профиль, если настроено каскадное удаление).
        
        Args:
            id: ID записи для удаления
            
        Returns:
            bool: True если запись была удалена, False если не найдена
        """
        result = await self.db.execute(
            delete(self.model_class).where(self.model_class.id == id)
        )
        await self.db.commit()
        return result.rowcount > 0

    async def soft_delete(self, id: int) -> bool:
        """
        Выполняет мягкое удаление записи.
        
        Вместо физического удаления устанавливает статус is_active = False.
        Запись остается в базе данных, но считается неактивной.
        
        Args:
            id: ID записи для мягкого удаления
            
        Returns:
            bool: True если статус был изменен, False если запись не найдена
        """
        result = await self.db.execute(
            update(self.model_class)
            .where(self.model_class.id == id)
            .values(is_active=False)
        )
        await self.db.commit()
        return result.rowcount > 0 