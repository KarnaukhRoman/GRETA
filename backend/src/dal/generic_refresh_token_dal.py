# Типізація для Generic DAL
from datetime import datetime, timedelta
from typing import TypeVar, Generic, Type, Optional, List, Union

from sqlalchemy import select, delete, and_, update
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T", bound="BaseRefreshToken")


class GenericRefreshTokenDAL(Generic[T]):
    """
    Универсальный Data Access Layer для работы с refresh токенами.
    
    Предоставляет полный функционал для управления refresh токенами:
    создание, валидация, отзыв, очистка и статистика.
    Может работать с любыми типами refresh токенов (Admin, User, Student, Employer).
    
    Attributes:
        db: Асинхронная сессия базы данных
        model_class: Класс модели refresh токена
        user_id_field: Имя поля для связи с пользователем (admin_id, user_id, etc.)
    """

    def __init__(self, db: AsyncSession, model_class: Type[T], user_id_field: str = "user_id"):
        """
        Инициализирует GenericRefreshTokenDAL.
        
        Args:
            db: Асинхронная сессия базы данных
            model_class: Класс модели refresh токена
            user_id_field: Имя поля для связи с пользователем (по умолчанию "user_id")
        """
        self.db = db
        self.model_class = model_class
        self.user_id_field = user_id_field

    async def create(self, refresh_token: T) -> T:
        """
        Создает новый refresh токен в базе данных.
        
        Args:
            refresh_token: Объект refresh токена для создания
            
        Returns:
            T: Созданный объект токена с обновленными данными
        """
        self.db.add(refresh_token)
        await self.db.commit()
        await self.db.refresh(refresh_token)
        return refresh_token

    async def create_token(self, user_id: int, token_hash: str, expires_at: datetime) -> T:
        """
        Создает новый токен с заданными параметрами.
        
        Удобный метод для создания токена без предварительного создания объекта.
        
        Args:
            user_id: ID пользователя (админа, студента, etc.)
            token_hash: Хеш токена для безопасного хранения
            expires_at: Дата и время истечения токена
            
        Returns:
            T: Созданный объект токена
        """
        token_data = {
            self.user_id_field: user_id,
            "token_hash": token_hash,
            "expires_at": expires_at
        }
        refresh_token = self.model_class(**token_data)
        return await self.create(refresh_token)

    async def get_by_hash(self, token_hash: str) -> Optional[T]:
        """
        Находит токен по его хешу.
        
        Args:
            token_hash: Хеш токена для поиска
            
        Returns:
            T: Объект токена или None если не найден
        """
        result = await self.db.execute(
            select(self.model_class).where(self.model_class.token_hash == token_hash)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, token_id: int) -> Optional[T]:
        """
        Находит токен по его ID.
        
        Args:
            token_id: ID токена для поиска
            
        Returns:
            T: Объект токена или None если не найден
        """
        result = await self.db.execute(
            select(self.model_class).where(self.model_class.id == token_id)
        )
        return result.scalar_one_or_none()

    async def get_user_active_tokens(self, user_id: int) -> List[T]:
        """
        Получает все активные токены пользователя.
        
        Возвращает только неотозванные и неистекшие токены,
        отсортированные по времени последнего использования.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            List[T]: Список активных токенов пользователя
        """
        result = await self.db.execute(
            select(self.model_class)
            .where(
                and_(
                    getattr(self.model_class, self.user_id_field) == user_id,
                    self.model_class.is_revoked == False,
                    self.model_class.expires_at > datetime.utcnow(),
                )
            )
            .order_by(self.model_class.last_used_at.desc())
        )
        return list(result.scalars().all())

    async def get_all_user_tokens(self, user_id: int) -> List[T]:
        """
        Получает все токены пользователя (включая отозванные).
        
        Args:
            user_id: ID пользователя
            
        Returns:
            List[T]: Список всех токенов пользователя, отсортированных по дате создания
        """
        result = await self.db.execute(
            select(self.model_class)
            .where(getattr(self.model_class, self.user_id_field) == user_id)
            .order_by(self.model_class.created_at.desc())
        )
        return list(result.scalars().all())

    async def update_last_used(self, token: T) -> T:
        """
        Обновляет время последнего использования токена.
        
        Args:
            token: Объект токена для обновления
            
        Returns:
            T: Обновленный объект токена
        """
        token.last_used_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(token)
        return token

    async def revoke_token(self, token: T, reason: str = "manual") -> T:
        """
        Отзывает токен.
        
        Устанавливает флаг is_revoked = True и записывает причину отзыва.
        
        Args:
            token: Объект токена для отзыва
            reason: Причина отзыва токена
            
        Returns:
            T: Отозванный объект токена
        """
        token.revoke(reason)
        await self.db.commit()
        await self.db.refresh(token)
        return token

    async def revoke_user_tokens(
        self,
        user_id: int,
        exclude_token_hash: Optional[str] = None,
        reason: str = "manual",
    ) -> int:
        """
        Отзывает все активные токены пользователя.
        
        Полезно при выходе из всех устройств или смене пароля.
        Позволяет исключить определенный токен из отзыва.
        
        Args:
            user_id: ID пользователя
            exclude_token_hash: Хеш токена, который исключается из отзыва
            reason: Причина отзыва токенов
            
        Returns:
            int: Количество отозванных токенов
        """
        query = select(self.model_class).where(
            and_(
                getattr(self.model_class, self.user_id_field) == user_id,
                self.model_class.is_revoked == False,
            )
        )

        if exclude_token_hash:
            query = query.where(self.model_class.token_hash != exclude_token_hash)

        result = await self.db.execute(query)
        tokens = result.scalars().all()

        revoked_count = 0
        for token in tokens:
            token.revoke(reason)
            revoked_count += 1

        await self.db.commit()
        return revoked_count

    async def bulk_revoke_by_ids(
        self, token_ids: List[int], reason: str = "bulk_revoke"
    ) -> int:
        """
        Массово отзывает токены по их ID.
        
        Эффективный способ отозвать множество токенов одним запросом.
        
        Args:
            token_ids: Список ID токенов для отзыва
            reason: Причина отзыва токенов
            
        Returns:
            int: Количество отозванных токенов
        """
        await self.db.execute(
            update(self.model_class)
            .where(self.model_class.id.in_(token_ids))
            .values(
                is_revoked=True, revoked_at=datetime.utcnow(), revoked_reason=reason
            )
        )
        await self.db.commit()
        return len(token_ids)

    async def cleanup_expired_tokens(self, user_id: Optional[int] = None) -> int:
        """
        Удаляет просроченные токены.
        
        Очищает токены, у которых expires_at <= текущее время.
        Может очищать токены конкретного пользователя или всех пользователей.
        
        Args:
            user_id: ID пользователя для очистки (None для всех пользователей)
            
        Returns:
            int: Количество удаленных токенов
        """
        query = delete(self.model_class).where(
            self.model_class.expires_at <= datetime.utcnow()
        )

        if user_id:
            query = query.where(getattr(self.model_class, self.user_id_field) == user_id)

        result = await self.db.execute(query)
        await self.db.commit()
        return result.rowcount

    async def cleanup_revoked_tokens(self, older_than_days: int = 30) -> int:
        """
        Удаляет старые отозванные токены.
        
        Очищает отозванные токены, которые старше указанного количества дней.
        Помогает поддерживать размер базы данных в разумных пределах.
        
        Args:
            older_than_days: Удалять токены старше указанного количества дней
            
        Returns:
            int: Количество удаленных токенов
        """
        cutoff_date = datetime.utcnow() - timedelta(days=older_than_days)

        result = await self.db.execute(
            delete(self.model_class).where(
                and_(
                    self.model_class.is_revoked == True,
                    self.model_class.revoked_at <= cutoff_date,
                )
            )
        )
        await self.db.commit()
        return result.rowcount

    async def get_stats(self, user_id: Optional[int] = None) -> dict:
        """
        Получает статистику токенов.
        
        Возвращает подробную статистику по токенам:
        общее количество, активные, просроченные, отозванные.
        
        Args:
            user_id: ID пользователя для статистики (None для всех пользователей)
            
        Returns:
            dict: Словарь со статистикой токенов
        """
        base_query = select(self.model_class)
        if user_id:
            base_query = base_query.where(getattr(self.model_class, self.user_id_field) == user_id)

        # Загальна кількість
        total_result = await self.db.execute(base_query)
        total_count = len(list(total_result.scalars().all()))

        # Активні токени
        active_result = await self.db.execute(
            base_query.where(
                and_(
                    self.model_class.is_revoked == False,
                    self.model_class.expires_at > datetime.utcnow(),
                )
            )
        )
        active_count = len(list(active_result.scalars().all()))

        # Прострочені
        expired_result = await self.db.execute(
            base_query.where(
                and_(
                    self.model_class.is_revoked == False,
                    self.model_class.expires_at <= datetime.utcnow(),
                )
            )
        )
        expired_count = len(list(expired_result.scalars().all()))

        # Відкликані
        revoked_result = await self.db.execute(
            base_query.where(self.model_class.is_revoked == True)
        )
        revoked_count = len(list(revoked_result.scalars().all()))

        return {
            "total": total_count,
            "active": active_count,
            "expired": expired_count,
            "revoked": revoked_count,
            "table_name": self.model_class.__tablename__,
        }
