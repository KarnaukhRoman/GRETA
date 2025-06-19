from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, async_sessionmaker, AsyncSession
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from core.config import settings


class DatabaseConnector:
    """
    Класс для управления подключением к базе данных.
    
    Создает и управляет подключением к базе данных через SQLAlchemy.
    Предоставляет сессии для работы с базой данных.
    
    Attributes:
        engine: Движок SQLAlchemy для подключения к БД
        session_factory: Фабрика сессий для создания сессий БД
    """
    
    def __init__(
            self,
            url: str = None,
            echo: bool = False,
            echo_pool : bool = False,
            pool_size: int = 5,
            max_overflow: int = 10,
    ) -> None:
        """
        Инициализирует подключение к базе данных.
        
        Args:
            url: URL подключения к базе данных. 
                         Если не указан, берется из настроек.
            echo: Флаг логирования SQL запросов
            echo_pool: Флаг логирования пула соединений
            pool_size: Размер пула соединений
            max_overflow: Максимальное количество дополнительных соединений
        """
        # Используем переданный URL или берем из настроек
        self.url = url or settings.db.db_url
        
        # Создаем движок SQLAlchemy
        self.engine: AsyncEngine = create_async_engine(
            url=self.url,
            echo=echo,
            echo_pool=echo_pool,
            pool_size=pool_size,
            max_overflow=max_overflow
        )
        
        # Создаем фабрику сессий
        self.session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
            class_=AsyncSession
        )


    async def dispose(self) -> None:
        await self.engine.dispose()


    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Создает новую сессию базы данных.
        
        Returns:
            AsyncGenerator[AsyncSession, None]: Генератор сессий для работы с БД
        """
        async with self.session_factory() as session:
            yield session


    def get_session_sync(self):
        """
        Создает синхронную сессию базы данных.
        
        Returns:
            Session: Сессия SQLAlchemy для работы с БД
        """
        return self.session_factory()


    def create_tables(self):
        """
        Создает все таблицы в базе данных.
        
        Импортирует все модели и создает соответствующие таблицы.
        Используется для инициализации базы данных.
        """
        # Импортируем все модели для их регистрации
        from models import admins, users, students, employers
        
        # Создаем все таблицы
        from core.db.base import Base
        Base.metadata.create_all(bind=self.engine)


# Создаем глобальный экземпляр подключения к БД
db_connector = DatabaseConnector(
    url=settings.db.db_url,
    echo=settings.db.db_echo,
    echo_pool=settings.db.db_echo_pool,
    pool_size=settings.db.db_pool_size,
    max_overflow=settings.db.db_max_overflow,
)