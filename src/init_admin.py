import asyncio
from getpass import getpass
from sqlalchemy import select
from models.admins import Admin
from core.db.db_connector import db_connector
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
db = db_connector
async def init_admin():
    async with db.get_session() as session:
        # Перевіряємо, чи є вже користувачі
        result = await session.execute(select(Admin))
        if result.scalars().first():
            print("🛑 Користувачі вже існують. Створення адміністратора недоступне.")
            return

        email = "super_admin@greta.com".strip()
        password = getpass("Введіть пароль: ").strip()

        # Створення користувача
        hashed_password = pwd_context.hash(password)
        user_super_admin = Admin(email=email, password=hashed_password, is_super_admin=True)
        session.add(user_super_admin)
        await session.flush()  # потрібен для user.id

        print(f"✅ Адміністратор {email} успішно створений.")

if __name__ == "__main__":
    asyncio.run(init_admin())
