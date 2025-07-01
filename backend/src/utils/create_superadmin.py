#!/usr/bin/env python3
"""
Скрипт для створення супер-адміністратора в БД
Використання: python create_superuser.py
"""
import asyncio
import sys
import os
from datetime import datetime, timedelta, timezone
import bcrypt
# from passlib.context import CryptContext
from sqlalchemy import select

# Додаємо шлях до проекту
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.db.db_connector import db_connector
from models.admins import Admin
# Модель Admin


# Налаштування супер-адміністратора
SUPERUSER_EMAIL = "admin@greta.com"
SUPERUSER_PASSWORD = "123456"
SUPERUSER_FIRST_NAME = "Super"
SUPERUSER_LAST_NAME = "Admin"

# Хешування паролів
# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# def hash_password(password: str) -> str:
#     return pwd_context.hash(password)
def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

async def main():
    print("🚀 Створення супер-адміністратора...")

    async for session in db_connector.get_session():
        try:
            # Перевіряємо чи існує супер-адміністратор
            result = await session.execute(
                select(Admin).where(Admin.email == SUPERUSER_EMAIL)
            )
            existing_admin = result.scalar_one_or_none()

            if existing_admin:
                print(f"⚠️  Адміністратор з email {SUPERUSER_EMAIL} вже існує!")
                return

            # Створюємо супер-адміністратора
            hashed_password = hash_password(SUPERUSER_PASSWORD)

            superuser = Admin(
                first_name=SUPERUSER_FIRST_NAME,
                last_name=SUPERUSER_LAST_NAME,
                email=SUPERUSER_EMAIL,
                password=hashed_password,
                is_super_admin=True,
                refresh_token="dummy_token",
                token_expires_at=datetime.now(timezone.utc) + timedelta(days=1),
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc)
            )

            session.add(superuser)
            await session.commit()
            await session.refresh(superuser)

            print("✅ Супер-адміністратор успішно створений!")
            print(f"📧 Email: {superuser.email}")
            print(f"👤 Ім'я: {superuser.first_name} {superuser.last_name}")
            print(f"🔑 Пароль: {SUPERUSER_PASSWORD}")
            print(f"🆔 ID: {superuser.id}")

        except Exception as e:
            await session.rollback()
            print(f"❌ Помилка: {str(e)}")
            sys.exit(1)

        break  # Виходимо з циклу після першої ітерації

    await db_connector.dispose()


if __name__ == "__main__":
    asyncio.run(main())