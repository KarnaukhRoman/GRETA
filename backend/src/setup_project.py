import sys
import os

# Add src to path if needed
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.core.config.config import settings
from src.models.users import User, Role, UserRole, UserProfile
from sqlalchemy.exc import IntegrityError
import bcrypt  # pip install bcrypt

# 1. Database connection settings
db_url = settings.db.db_url.replace("asyncmy", "pymysql")  # sync for script

engine = create_engine(db_url)
Session = sessionmaker(bind=engine)

# 2. Roles to populate
ROLES = ["admin", "super_admin", "professeur", "stagiaire", "tuteur", "prof_referent"]

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def main():
    session = Session()
    try:
        # 3. Populate roles
        for role_name in ROLES:
            if not session.query(Role).filter_by(name=role_name).first():
                session.add(Role(name=role_name))
        session.commit()
        print("Roles have been successfully added.")

        # 4. Create super admin
        email = input("Super admin email: ").strip()
        password = input("Super admin password: ").strip()
        first_name = input("First name: ").strip()
        last_name = input("Last name: ").strip()

        if session.query(User).filter_by(email=email).first():
            print("A user with this email already exists!")
            return

        user = User(
            email=email,
            password=hash_password(password),
            is_active=True,
        )
        session.add(user)
        session.flush()  # to get user.id

        # Profile
        profile = UserProfile(
            user_id=user.id,
            first_name=first_name,
            last_name=last_name,
            phone_number=""
        )
        session.add(profile)

        # Assign roles
        super_admin_role = session.query(Role).filter_by(name="super_admin").first()
        admin_role = session.query(Role).filter_by(name="admin").first()
        session.add(UserRole(user_id=user.id, role_id=super_admin_role.id))
        session.add(UserRole(user_id=user.id, role_id=admin_role.id))

        session.commit()
        print("Super admin has been successfully created!")

    except IntegrityError as e:
        session.rollback()
        print("Error:", e)
    finally:
        session.close()

if __name__ == "__main__":
    main() 