import asyncio
from getpass import getpass
from sqlalchemy import select
from src.models.users import User, Role, UserRole
from src.database.connect import Database
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
db = Database()
async def init_admin():
    async with db.get_session() as session:
        # Перевіряємо, чи є вже користувачі
        result = await session.execute(select(User))
        if result.scalars().first():
            print("🛑 Користувачі вже існують. Створення адміністратора недоступне.")
            return

        email = input("Введіть email адміністратора: ").strip()
        password = getpass("Введіть пароль: ").strip()

        # Створення користувача
        hashed_password = pwd_context.hash(password)
        admin_user = User(email=email, password=hashed_password)
        session.add(admin_user)
        await session.flush()  # потрібен для user.id

        # Перевірка/створення ролі admin
        role_result = await session.execute(select(Role).where(Role.name == "admin"))
        admin_role = role_result.scalar_one_or_none()
        if not admin_role:
            admin_role = Role(name="admin")
            session.add(admin_role)
            await session.flush()

        # Прив'язка ролі
        session.add(UserRole(user_id=admin_user.id, role_id=admin_role.id))

        await session.commit()
        print(f"✅ Адміністратор {email} успішно створений.")

if __name__ == "__main__":
    asyncio.run(init_admin())
