# Типізація для Generic DAL
from datetime import datetime, timedelta
from typing import TypeVar, Generic, Type, Optional, List, Union

from sqlalchemy import select, delete, and_, update
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T", bound="BaseRefreshToken")


class GenericRefreshTokenDAL(Generic[T]):
    """
    Універсальний DAL для роботи з різними таблицями refresh токенів
    """

    def __init__(self, db: AsyncSession, model_class: Type[T], user_id_field: str = "user_id"):
        self.db = db
        self.model_class = model_class
        self.user_id_field = user_id_field

    async def create(self, refresh_token: T) -> T:
        """Створює новий refresh токен"""
        self.db.add(refresh_token)
        await self.db.commit()
        await self.db.refresh(refresh_token)
        return refresh_token

    async def create_token(self, user_id: int, token_hash: str, expires_at: datetime) -> T:
        """Створює новий токен з параметрами"""
        token_data = {
            self.user_id_field: user_id,
            "token_hash": token_hash,
            "expires_at": expires_at
        }
        refresh_token = self.model_class(**token_data)
        return await self.create(refresh_token)

    async def get_by_hash(self, token_hash: str) -> Optional[T]:
        """Знаходить токен за хешем"""
        result = await self.db.execute(
            select(self.model_class).where(self.model_class.token_hash == token_hash)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, token_id: int) -> Optional[T]:
        """Знаходить токен за ID"""
        result = await self.db.execute(
            select(self.model_class).where(self.model_class.id == token_id)
        )
        return result.scalar_one_or_none()

    async def get_user_active_tokens(self, user_id: int) -> List[T]:
        """Отримує всі активні токени користувача"""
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
        """Отримує всі токени користувача (включно з відкликаними)"""
        result = await self.db.execute(
            select(self.model_class)
            .where(getattr(self.model_class, self.user_id_field) == user_id)
            .order_by(self.model_class.created_at.desc())
        )
        return list(result.scalars().all())

    async def update_last_used(self, token: T) -> T:
        """Оновлює last_used_at для токену"""
        token.last_used_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(token)
        return token

    async def revoke_token(self, token: T, reason: str = "manual") -> T:
        """Відкликає токен"""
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
        """Відкликає токени користувача"""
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
        """Масово відкликає токени за ID"""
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
        """Видаляє прострочені токени"""
        query = delete(self.model_class).where(
            self.model_class.expires_at <= datetime.utcnow()
        )

        if user_id:
            query = query.where(getattr(self.model_class, self.user_id_field) == user_id)

        result = await self.db.execute(query)
        await self.db.commit()
        return result.rowcount

    async def cleanup_revoked_tokens(self, older_than_days: int = 30) -> int:
        """Видаляє старі відкликані токени"""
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
        """Отримує статистику токенів"""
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
