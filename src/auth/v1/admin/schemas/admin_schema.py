from typing import Optional
from datetime import datetime

from pydantic import BaseModel, EmailStr


class AdminBase(BaseModel):
    """
    Базовая схема администратора.
    
    Содержит общие поля для всех операций с администраторами.
    Используется как основа для других схем.
    
    Attributes:
        first_name: Имя администратора
        last_name: Фамилия администратора
        email: Email адрес
        is_super_admin: Флаг супер-администратора
        is_active: Флаг активности аккаунта
    """
    
    first_name: str
    last_name: str
    email: EmailStr
    is_super_admin: Optional[bool] = False
    is_active: Optional[bool] = True


class AdminCreate(AdminBase):
    """
    Схема для создания нового администратора.
    
    Наследует AdminBase и добавляет поле password.
    
    Attributes:
        password: Пароль администратора
    """
    
    password: str


class AdminUpdate(BaseModel):
    """
    Схема для обновления администратора.
    
    Все поля опциональные, так как обновление может быть частичным.
    
    Attributes:
        first_name: Имя администратора (опционально)
        last_name: Фамилия администратора (опционально)
        email: Email адрес (опционально)
        password: Пароль (опционально)
        is_super_admin: Флаг супер-администратора (опционально)
        is_active: Флаг активности аккаунта (опционально)
    """
    
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    is_super_admin: Optional[bool] = None
    is_active: Optional[bool] = None


class AdminResponse(AdminBase):
    """
    Схема ответа с данными администратора.
    
    Наследует AdminBase и добавляет поля id и временные метки.
    Пароль не включается в ответ по соображениям безопасности.
    
    Attributes:
        id: Уникальный идентификатор администратора
        created_at: Время создания записи
        updated_at: Время последнего обновления
    """
    
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        """
        Конфигурация Pydantic.
        
        Позволяет создавать объекты из ORM моделей.
        """
        from_attributes = True


class AdminLogin(BaseModel):
    """
    Схема для входа администратора в систему.
    
    Содержит только поля, необходимые для аутентификации.
    
    Attributes:
        email: Email адрес администратора
        password: Пароль администратора
    """
    
    email: EmailStr
    password: str


class AdminTokenResponse(BaseModel):
    """
    Схема ответа с токенами аутентификации.
    
    Возвращается после успешного входа в систему.
    
    Attributes:
        access_token: JWT access токен
        refresh_token: Refresh токен для получения нового access токена
        token_type: Тип токена (обычно "bearer")
        admin: Данные администратора
    """
    
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    admin: AdminResponse
