from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
import uvicorn
from fastapi.security import OAuth2PasswordBearer

from src.core.config import settings

from auth.v1.admin.routes import admin_router
from core.db import db_connector
from init_admin import create_super_admin


def create_app() -> FastAPI:
    """
    Создает и настраивает экземпляр FastAPI приложения.
    
    Инициализирует приложение с настройками CORS, подключает роуты
    и создает супер-администратора при первом запуске.
    
    Returns:
        FastAPI: Настроенное приложение
    """
    # Создаем экземпляр FastAPI с метаданными
    app = FastAPI(
        default_response_class=ORJSONResponse,
        title="GRETA",
        description="API для образовательной платформы GRETA с поддержкой ролей: администраторы, учителя, студенты, работодатели",
        version="1.0.0",
        docs_url="/docs",  # Swagger UI
        redoc_url="/redoc"  # ReDoc документация
    )
    
    # Настраиваем CORS для работы с фронтендом
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # В продакшене указать конкретные домены
        allow_credentials=True,
        allow_methods=["*"],  # Разрешаем все HTTP методы
        allow_headers=["*"],  # Разрешаем все заголовки
    )
    
    # Подключаем роуты для разных модулей
    # Префикс /api/v1/admin для всех административных эндпоинтов
    app.include_router(
        admin_router,
        prefix="/api/v1/admin",
        tags=["Администраторы"]
    )
    
    return app


# Создаем экземпляр приложения
app = create_app()


@app.on_event("startup")
async def startup_event():
    """
    Событие запуска приложения.
    
    Выполняется при старте FastAPI приложения.
    Создает таблицы в базе данных и инициализирует супер-администратора.
    """
    # Создаем таблицы в базе данных
    db_connector.create_tables()
    
    # Создаем супер-администратора при первом запуске
    await create_super_admin()


@app.get("/")
async def root():
    """
    Корневой эндпоинт приложения.
    
    Возвращает информацию о приложении и ссылки на документацию.
    
    Returns:
        dict: Информация о приложении
    """
    return {
        "message": "Добро пожаловать в GRETA Educational Platform API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "description": "API для образовательной платформы с поддержкой ролей"
    }


@app.get("/health")
async def health_check():
    """
    Эндпоинт проверки здоровья приложения.
    
    Используется для мониторинга и проверки работоспособности API.
    
    Returns:
        dict: Статус приложения
    """
    return {
        "status": "healthy",
        "message": "GRETA API is running"
    }


@asynccontextmanager
async def lifespan(app: FastAPI):
    # StratUp application

    yield
    # ShotDown application
    print("dispose engine")
    await db_connector.dispose()


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.run.host,
        port=settings.run.http_port,
        reload=True
    )