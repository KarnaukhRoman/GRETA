from typing import List

from fastapi import HTTPException

from passlib.context import CryptContext
from sqlalchemy.orm import Session
from typing import Optional

from auth.v1.admin.dal.admin_dal import AdminDAL
from auth.v1.admin.schemas.admin_schema import AdminCreate, AdminUpdate, AdminResponse
from auth.v1.admin.services.auth_services import AuthService
from models import Admin


class AdminAppService:
    """
    Сервис для работы с администраторами.
    
    Предоставляет бизнес-логику для операций с администраторами:
    создание, чтение, обновление, удаление, аутентификация.
    Использует AdminDAL для работы с базой данных.
    
    Attributes:
        admin_dal: Экземпляр AdminDAL для работы с БД
        pwd_context: Контекст для хеширования паролей
    """

    def __init__(self, db: Session):
        """
        Инициализирует сервис администраторов.
        
        Args:
            db: Сессия базы данных
        """
        self.admin_dal = AdminDAL(db)
        # Контекст для хеширования паролей с использованием bcrypt
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def _hash_password(self, password: str) -> str:
        """
        Хеширует пароль с использованием bcrypt.
        
        Args:
            password: Пароль в открытом виде
            
        Returns:
            str: Хешированный пароль
        """
        return self.pwd_context.hash(password)

    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Проверяет соответствие пароля его хешу.
        
        Args:
            plain_password: Пароль в открытом виде
            hashed_password: Хешированный пароль
            
        Returns:
            bool: True если пароли совпадают, False в противном случае
        """
        return self.pwd_context.verify(plain_password, hashed_password)

    async def service_get_admin_by_id(self, admin_id: int):
        existing_admin = await self.admin_dal.get_by_id(admin_id)
        if not existing_admin:
            raise HTTPException(
                status_code=404, detail=f"Employer with id {admin_id} not exists"
            )
        return existing_admin

    async def service_get_all_admins(self, status) -> List[Admin]:
        return await self.admin_dal.get_all_admins(status)

    async def service_create_admin(self, data: AdminCreate):
        data.password = self._hash_password(data.password)
        new_admin = await self.admin_dal.create(data)
        return new_admin

    async def service_update_admin(self, admin_id: int, data: AdminUpdate):
        admin = await self.admin_dal.get_by_id(admin_id)
        if not admin:
            raise HTTPException(
                status_code=404, detail=f"Employer with id {admin_id} not exists"
            )
        if data.password:
            data.password = self._hash_password(data.password)

        # new_data = data.model_dump()
        return await self.admin_dal.update(admin_id, data)

    async def service_delete_admin(self, admin_id: int, token_data):
        # user_data = await self.auth_service.get_user_data_from_token(token)

        if not token_data.is_super_admin:
            raise HTTPException(
                status_code=403,
                detail="You do not have enough rights to perform this action. Super administrator status is required.",
            )
        delete_admin = await self.admin_dal.delete_admin(admin_id)
        return delete_admin

    async def service_refresh_token(self, refresh_token: str):
        pass

    async def update_refresh_token(self, user: Admin, refresh_token: str):
        user.refresh_token = refresh_token
        await self.db.commit()

    def create_admin(self, admin_data: AdminCreate) -> AdminResponse:
        """
        Создает нового администратора.
        
        Хеширует пароль и создает запись в базе данных.
        
        Args:
            admin_data: Данные для создания администратора
            
        Returns:
            AdminResponse: Созданный администратор
            
        Raises:
            ValueError: Если администратор с таким email уже существует
        """
        # Проверяем, существует ли администратор с таким email
        existing_admin = self.admin_dal.get_by_email(admin_data.email)
        if existing_admin:
            raise ValueError(f"Admin with email {admin_data.email} already exists")
        
        # Хешируем пароль
        hashed_password = self._hash_password(admin_data.password)
        
        # Создаем данные администратора с хешированным паролем
        admin_dict = admin_data.model_dump()
        admin_dict["password"] = hashed_password
        
        # Создаем администратора через DAL
        admin = self.admin_dal.create(admin_dict)
        return AdminResponse.model_validate(admin)

    def get_admin_by_email(self, email: str) -> Optional[Admin]:
        """
        Получает администратора по email.
        
        Args:
            email: Email администратора
            
        Returns:
            Optional[Admin]: Администратор или None если не найден
        """
        return self.admin_dal.get_by_email(email)

    def get_all_admins(self, skip: int = 0, limit: int = 100) -> List[AdminResponse]:
        """
        Получает список всех администраторов с пагинацией.
        
        Args:
            skip: Количество записей для пропуска
            limit: Максимальное количество записей
            
        Returns:
            List[AdminResponse]: Список администраторов
        """
        admins = self.admin_dal.get_all(skip=skip, limit=limit)
        return [AdminResponse.model_validate(admin) for admin in admins]

    def update_admin(self, admin_id: int, admin_data: AdminUpdate) -> Optional[AdminResponse]:
        """
        Обновляет данные администратора.
        
        Если передается новый пароль, он хешируется перед сохранением.
        
        Args:
            admin_id: ID администратора для обновления
            admin_data: Новые данные администратора
            
        Returns:
            Optional[AdminResponse]: Обновленный администратор или None если не найден
        """
        # Получаем данные для обновления
        update_data = admin_data.model_dump(exclude_unset=True)
        
        # Если передается новый пароль, хешируем его
        if "password" in update_data:
            update_data["password"] = self._hash_password(update_data["password"])
        
        # Обновляем администратора через DAL
        admin = self.admin_dal.update(admin_id, update_data)
        if admin:
            return AdminResponse.model_validate(admin)
        return None

    def delete_admin(self, admin_id: int) -> bool:
        """
        Удаляет администратора по ID.
        
        Args:
            admin_id: ID администратора для удаления
            
        Returns:
            bool: True если администратор удален, False если не найден
        """
        return self.admin_dal.delete(admin_id)

    def authenticate_admin(self, email: str, password: str) -> Optional[Admin]:
        """
        Аутентифицирует администратора по email и паролю.
        
        Проверяет существование администратора и соответствие пароля.
        
        Args:
            email: Email администратора
            password: Пароль в открытом виде
            
        Returns:
            Optional[Admin]: Администратор если аутентификация успешна, None в противном случае
        """
        # Получаем администратора по email
        admin = self.admin_dal.get_by_email(email)
        if not admin:
            return None
        
        # Проверяем пароль
        if not self._verify_password(password, admin.password):
            return None
        
        # Проверяем активность аккаунта
        if not admin.is_active:
            return None
        
        return admin

    def is_super_admin(self, admin_id: int) -> bool:
        """
        Проверяет, является ли администратор супер-администратором.
        
        Args:
            admin_id: ID администратора
            
        Returns:
            bool: True если администратор является супер-администратором
        """
        admin = self.admin_dal.get_by_id(admin_id)
        return admin.is_super_admin if admin else False
