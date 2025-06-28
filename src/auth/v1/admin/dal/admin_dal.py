from typing import Optional

from sqlalchemy import update, delete, func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from dal.generic_refresh_token_dal import GenericRefreshTokenDAL
from dal.generic_dal import GenericDAL
from models import Admin
from models import AdminRefreshToken
from auth.v1.admin.schemas.admin_schema import AdminCreate, AdminUpdate


class AdminDAL(GenericDAL[Admin, None, AdminCreate, AdminUpdate]):
    """
    Data Access Layer для работы с администраторами.
    
    Наследует базовый CRUD функционал от GenericDAL и добавляет
    специфичные методы для работы с администраторами.
    
    Attributes:
        refresh_tokens: DAL для работы с refresh токенами администраторов
    """
    
    def __init__(self, db: AsyncSession):
        """
        Инициализирует AdminDAL.
        
        Args:
            db: Асинхронная сессия базы данных
        """
        super().__init__(
            db=db,
            model_class=Admin,
            profile_class=None,  # У админа нет отдельного профиля
            profile_relation_name=None
        )
        # Инициализируем DAL для refresh токенов с правильным полем admin_id
        self.refresh_tokens = GenericRefreshTokenDAL[AdminRefreshToken](
            db, AdminRefreshToken, user_id_field="admin_id"
        )

    async def get_admin_by_email(self, email: str):
        """
        Получает администратора по email адресу.
        
        Использует базовый метод get_by_field из GenericDAL для поиска
        по полю email.
        
        Args:
            email: Email адрес администратора
            
        Returns:
            Admin: Объект администратора или None если не найден
        """
        return await self.get_by_field("email", email)

    async def check_email_exists(self, email: str, exclude_admin_id: int = None):
        """
        Проверяет существование email адреса в системе.
        
        Полезно при создании/обновлении администратора для проверки
        уникальности email. Позволяет исключить текущего администратора
        при обновлении его данных.
        
        Args:
            email: Email адрес для проверки
            exclude_admin_id: ID администратора, который исключается из проверки
                             (используется при обновлении данных)
                             
        Returns:
            bool: True если email существует, False если нет
        """
        stmt = select(Admin).where(Admin.email == email)
        if exclude_admin_id:
            stmt = stmt.where(Admin.id != exclude_admin_id)
        result = await self.db.execute(stmt)
        return result.unique().scalar_one_or_none() is not None

    async def get_admin_with_relations(self, admin_id: int):
        """
        Получает администратора со всеми связанными данными.
        
        Загружает администратора вместе с его refresh токенами.
        Используется для полной проверки данных и логирования.
        
        Args:
            admin_id: ID администратора
            
        Returns:
            Admin: Объект администратора с загруженными связями или None
        """
        result = await self.db.execute(
            select(Admin)
            .options(selectinload(Admin.refresh_tokens))
            .where(Admin.id == admin_id)
        )
        return result.scalar_one_or_none()

    async def get_all_admins(self, status):
        """
        Получает список всех администраторов с фильтрацией по статусу.
        
        Загружает администраторов вместе с их refresh токенами
        и фильтрует по статусу активности.
        
        Args:
            status: Статус для фильтрации ("active", "inactive" или None для всех)
                   
        Returns:
            List[Admin]: Список администраторов с загруженными связями
        """
        stmt = select(Admin).options(selectinload(Admin.refresh_tokens))
        if status == "active":
            stmt = stmt.where(Admin.is_active == True)
        elif status == "inactive":
            stmt = stmt.where(Admin.is_active == False)

        result = await self.db.execute(stmt)
        return result.unique().scalars().all()

    async def get_stats(self):
        """
        Получает статистику по администраторам.
        
        Возвращает количество активных, неактивных и общее количество
        администраторов в системе.
        
        Returns:
            dict: Словарь со статистикой админов
        """
        # Общее количество админов
        total_result = await self.db.execute(select(func.count(Admin.id)))
        total_count = total_result.scalar()

        # Активные админы
        active_result = await self.db.execute(
            select(func.count(Admin.id)).where(Admin.is_active == True)
        )
        active_count = active_result.scalar()

        # Неактивные админы
        inactive_count = total_count - active_count

        return {
            "total": total_count,
            "active": active_count,
            "inactive": inactive_count
        }
