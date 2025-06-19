import asyncio
from getpass import getpass
from sqlalchemy import select
from models.admins import Admin
from core.db.db_connector import db_connector
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from core.config.config import settings

async def create_super_admin():
    """
    Создает супер-администратора при первом запуске приложения.
    
    Проверяет существование супер-администратора в базе данных.
    Если супер-администратор не существует, создает его с данными
    из конфигурации приложения.
    
    Данные супер-администратора берутся из переменных окружения:
    - admin_email: Email супер-администратора
    - admin_password: Пароль супер-администратора
    - admin_first_name: Имя супер-администратора
    - admin_last_name: Фамилия супер-администратора
    
    Returns:
        Admin: Созданный супер-администратор или None если уже существует
    """
    # Создаем контекст для хеширования паролей
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    # Получаем сессию базы данных
    db = db_connector.get_session()
    
    try:
        # Проверяем, существует ли уже супер-администратор
        existing_admin = db.query(Admin).filter(
            Admin.email == settings.admin_email
        ).first()
        
        if existing_admin:
            print(f"Супер-администратор с email {settings.admin_email} уже существует")
            return existing_admin
        
        # Хешируем пароль супер-администратора
        hashed_password = pwd_context.hash(settings.admin_password)
        
        # Создаем нового супер-администратора
        super_admin = Admin(
            first_name=settings.admin_first_name,
            last_name=settings.admin_last_name,
            email=settings.admin_email,
            password=hashed_password,
            is_super_admin=True,
            is_active=True
        )
        
        # Добавляем в базу данных
        db.add(super_admin)
        db.commit()
        db.refresh(super_admin)
        
        print(f"Создан супер-администратор: {settings.admin_first_name} {settings.admin_last_name}")
        print(f"Email: {settings.admin_email}")
        print("Пароль: (указан в конфигурации)")
        
        return super_admin
        
    except Exception as e:
        print(f"Ошибка при создании супер-администратора: {e}")
        db.rollback()
        return None
        
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(create_super_admin())
