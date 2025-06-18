# src/auth/v1/admin/services/auth_service.py

from datetime import datetime, timedelta, timezone
from typing import Optional, Annotated
from jose import JWTError, jwt, ExpiredSignatureError
from passlib.context import CryptContext
from passlib.exc import InvalidTokenError
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
import bcrypt
from auth.v1.admin.schemas.schemas import UserDataFromToken
from models import Admin
from core.config import settings  # зручно зберігати секрет тут


class AuthService:

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    SECRET_KEY = settings.jwt.jwt_secret
    ALGORITHM = settings.jwt.jwt_algorithm
    JWT_TIME_EXPIRES = settings.jwt.jwt_access_time
    JWT_REFRESH_DAY = settings.jwt.jwt_refresh_days

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), hashed_password.encode("utf-8")
        )

    def get_password_hash(self, password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    # def verify_password(self, plain_password, hashed_password) -> bool:
    #     return self.pwd_context.verify(plain_password, hashed_password)
    #
    # def get_password_hash(self, password: str) -> str:
    #     return self.pwd_context.hash(password)

    oauth2_scheme = OAuth2PasswordBearer(
        tokenUrl=settings.api.admin_auth_prefix_login + "/login", auto_error=False
    )

    async def create_access_token(
        self, data: dict, expires_delta: Optional[timedelta] = None
    ):
        to_encode = data.copy()
        print(data)

        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(
                minutes=self.JWT_TIME_EXPIRES
            )

        to_encode.update(
            {"iat": datetime.now(timezone.utc), "exp": expire, "type": "access_token"}
        )
        print(to_encode)
        encoded_access_token = jwt.encode(
            to_encode, self.SECRET_KEY, algorithm=self.ALGORITHM
        )
        return encoded_access_token

    async def create_refresh_token(
        self, data: dict, expires_delta: Optional[timedelta] = None
    ):
        to_encode = data.copy()

        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(days=self.JWT_REFRESH_DAY)

        to_encode.update(
            {"iat": datetime.now(timezone.utc), "exp": expire, "type": "refresh_token"}
        )
        encoded_refresh_token = jwt.encode(
            to_encode, self.SECRET_KEY, algorithm=self.ALGORITHM
        )
        return encoded_refresh_token

    async def get_current_user(self, token: str = Depends(oauth2_scheme)):
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        if not token or not isinstance(token, str) or len(token.split(".")) != 3:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token format",
                headers={"WWW-Authenticate": "Bearer"},
            )
        try:
            # Decode JWT
            payload = jwt.decode(token, self.SECRET_KEY, algorithms=self.ALGORITHM)
            try:
                user_data = UserDataFromToken(**payload)
            except ValidationError as e:
                raise HTTPException(
                    status_code=401,
                    detail="Invalid token payload",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            return user_data
        except ExpiredSignatureError:
            raise HTTPException(
                status_code=401,
                detail="Token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except JWTError:
            raise HTTPException(
                status_code=401,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

    async def get_user_data_from_token(self, token: str) -> UserDataFromToken:
        try:
            payload = jwt.decode(token, self.SECRET_KEY, algorithms=self.ALGORITHM)
            try:
                user_data = UserDataFromToken(**payload)
            except ValidationError as e:
                raise HTTPException(
                    status_code=401,
                    detail="Invalid token payload",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            return user_data
        except ExpiredSignatureError:
            raise HTTPException(
                status_code=401,
                detail="Token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except JWTError:
            raise HTTPException(
                status_code=401,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

    # todo розібратись з цією функцією
    async def login(self, form_data: OAuth2PasswordRequestForm):
        result = await self.db.execute(
            select(Admin).where(Admin.email == form_data.username)
        )
        user: Optional[Admin] = result.scalar_one_or_none()

        if not user or not self.verify_password(form_data.password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Невірний email або пароль",
            )

        token_data = {"sub": str(user.id), "email": user.email}
        access_token = self.create_access_token(
            token_data,
        )
        refresh_token = self.create_refresh_token(
            token_data,
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
                "is_super_admin": user.is_super_admin,
            },
        }

    async def logout(self, user_id: int):
        # У спрощеному варіанті можна просто повертати підтвердження
        return {"message": f"User {user_id} logged out"}

    async def refresh_token(self, refresh_token: str):
        payload = self.decode_token(refresh_token)
        user_id = payload.get("sub")

        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type"
            )
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
            )

        token_data = {"sub": user_id, "email": payload.get("email")}

        new_access_token = self.create_access_token(
            token_data, expires_delta=timedelta(minutes=self.JWT_TIME_EXPIRES)
        )
        return {"access_token": new_access_token, "token_type": "bearer"}

    async def get_current_admin(self, token: str):
        payload = self.decode_token(token)
        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        result = await self.db.execute(select(Admin).where(Admin.id == int(user_id)))
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(status_code=404, detail="Admin not found")

        return user

    async def get_current_admin_token(
        self, token: Annotated[str, Depends(oauth2_scheme)]
    ):
        try:
            payload = self.decode_token(token)
            user_data = UserDataFromToken(**payload)
            user_id = payload.get("sub")
            print(user_data)

            if user_id is None:
                raise HTTPException(status_code=401, detail="Invalid token")
            return user_id
        except Exception as e:
            raise HTTPException(status_code=401, detail=str(e))

    def decode_token(self, token: str):
        try:
            payload = jwt.decode(token, self.SECRET_KEY, algorithms=["HS256"])
            return payload
        except JWTError:
            raise HTTPException(status_code=401, detail="Invalid token")


# import bcrypt
#
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
#
# app = FastAPI()
#
#
# def verify_password(plain_password, hashed_password):
#     return bcrypt.checkpw(
#         bytes(plain_password, encoding="utf-8"),
#         bytes(hashed_password, encoding="utf-8"),
#     )
#
#
# def get_password_hash(password):
#     return bcrypt.hashpw(
#         bytes(password, encoding="utf-8"),
#         bcrypt.gensalt(),
#     )
#     import bcrypt
#
#     def verify_password(plain_password: str, hashed_password: str) -> bool:
#         return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
#
#     def get_password_hash(password: str) -> str:
#         return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
# import bcrypt
#
# # Hash a password using bcrypt
# def hash_password(password):
#     pwd_bytes = password.encode('utf-8')
#     salt = bcrypt.gensalt()
#     hashed_password = bcrypt.hashpw(password=pwd_bytes, salt=salt)
#     return hashed_password
#
# # Check if the provided password matches the stored password (hashed)
# def verify_password(plain_password, hashed_password):
#     password_byte_enc = plain_password.encode('utf-8')
#     return bcrypt.checkpw(password = password_byte_enc , hashed_password = hashed_password)
