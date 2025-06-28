from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import hashlib
import secrets
from jose import JWTError, jwt, ExpiredSignatureError
from fastapi import HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession

from auth.v1.admin.dal.admin_dal import AdminDAL
from auth.v1.admin.services.auth_services import AuthService
from core.config import settings
from schemas.auth import DeviceInfo


class TokenService:
    """
    Сервис для работы с refresh токенами.
    
    Предоставляет высокоуровневые методы для управления refresh токенами:
    создание, валидация, отзыв, получение статистики.
    Обеспечивает безопасность через хеширование токенов и
    отслеживание информации об устройствах.
    
    Attributes:
        auth_service: Сервис аутентификации для работы с JWT
    """
    
    def __init__(self, auth_service: AuthService):
        """
        Инициализирует TokenService.
        
        Args:
            auth_service: Сервис аутентификации
        """
        self.auth_service = auth_service
    
    def hash_token(self, token: str) -> str:
        """
        Хеширует токен для безопасного хранения в базе данных.
        
        Использует SHA-256 для создания криптографического хеша.
        Это предотвращает утечку токенов даже при компрометации БД.
        
        Args:
            token: Исходный токен для хеширования
            
        Returns:
            str: Хеш токена в hex формате
        """
        return hashlib.sha256(token.encode()).hexdigest()
    
    def generate_token_id(self) -> str:
        """
        Генерирует уникальный ID для токена.
        
        Использует криптографически стойкий генератор случайных чисел
        для создания безопасного идентификатора.
        
        Returns:
            str: Уникальный токен ID
        """
        return secrets.token_urlsafe(32)
    
    def extract_device_info(self, request: Request) -> str:
        """
        Извлекает информацию об устройстве из HTTP запроса.
        
        Собирает данные о браузере, IP адресе и типе устройства
        для отслеживания сессий и безопасности.
        
        Args:
            request: FastAPI Request объект
            
        Returns:
            str: JSON строка с информацией об устройстве
        """
        user_agent = request.headers.get("user-agent", "")
        ip_address = request.client.host if request.client else ""
        
        device_info = DeviceInfo(
            user_agent=user_agent[:200] if user_agent else None,
            ip_address=ip_address,
            device_type=self._detect_device_type(user_agent)
        )
        
        return device_info.model_dump_json()
    
    def _detect_device_type(self, user_agent: str) -> str:
        """
        Определяет тип устройства по User-Agent строке.
        
        Анализирует User-Agent для классификации устройства
        на мобильное, планшет, десктоп или бот.
        
        Args:
            user_agent: User-Agent строка браузера
            
        Returns:
            str: Тип устройства ("mobile", "tablet", "desktop", "bot")
        """
        user_agent_lower = user_agent.lower()
        
        if "mobile" in user_agent_lower or "android" in user_agent_lower or "iphone" in user_agent_lower:
            return "mobile"
        elif "tablet" in user_agent_lower or "ipad" in user_agent_lower:
            return "tablet"
        elif "bot" in user_agent_lower or "crawler" in user_agent_lower:
            return "bot"
        else:
            return "desktop"
    
    async def create_refresh_token_record(
        self, 
        admin_dal: AdminDAL, 
        user_id: int, 
        refresh_token: str,
        request: Request
    ) -> None:
        """
        Создает запись refresh токена в базе данных.
        
        Хеширует токен для безопасного хранения и сохраняет
        информацию об устройстве для отслеживания сессий.
        
        Args:
            admin_dal: DAL для работы с администраторами
            user_id: ID пользователя (администратора)
            refresh_token: Исходный refresh токен
            request: HTTP запрос для извлечения информации об устройстве
        """
        token_hash = self.hash_token(refresh_token)
        expires_at = datetime.now(timezone.utc) + timedelta(days=self.auth_service.JWT_REFRESH_DAY)
        device_info = self.extract_device_info(request)
        
        # Создаем токен с device_info
        token_data = {
            admin_dal.refresh_tokens.user_id_field: user_id,
            "token_hash": token_hash,
            "expires_at": expires_at,
            "device_info": device_info
        }
        refresh_token_obj = admin_dal.refresh_tokens.model_class(**token_data)
        await admin_dal.refresh_tokens.create(refresh_token_obj)
    
    async def validate_refresh_token(
        self, 
        admin_dal: AdminDAL, 
        refresh_token: str
    ) -> Dict[str, Any]:
        """
        Валидирует refresh токен.
        
        Выполняет полную проверку токена:
        1. Декодирует JWT и проверяет подпись
        2. Проверяет тип токена (должен быть refresh_token)
        3. Ищет токен в базе данных по хешу
        4. Проверяет валидность (не отозван, не истек)
        5. Обновляет время последнего использования
        
        Args:
            admin_dal: DAL для работы с администраторами
            refresh_token: Refresh токен для валидации
            
        Returns:
            Dict[str, Any]: Словарь с данными токена (user_id, email, db_token)
            
        Raises:
            HTTPException: Если токен невалиден
        """
        try:
            # Декодируем JWT
            payload = jwt.decode(
                refresh_token, 
                self.auth_service.SECRET_KEY, 
                algorithms=[self.auth_service.ALGORITHM]
            )
            
            # Проверяем тип токена
            if payload.get("type") != "refresh_token":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token type"
                )
            
            user_id = payload.get("sub")
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token payload"
                )
            
            # Проверяем токен в БД
            token_hash = self.hash_token(refresh_token)
            db_token = await admin_dal.refresh_tokens.get_by_hash(token_hash)
            
            if not db_token:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token not found in database"
                )
            
            if not db_token.is_valid():
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token is invalid or expired"
                )
            
            # Обновляем время последнего использования
            await admin_dal.refresh_tokens.update_last_used(db_token)
            
            return {
                "user_id": int(user_id),
                "email": payload.get("email"),
                "db_token": db_token
            }
            
        except ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate token"
            )
    
    async def revoke_refresh_token(
        self, 
        admin_dal: AdminDAL, 
        refresh_token: str,
        reason: str = "manual"
    ) -> bool:
        """
        Отзывает refresh токен.
        
        Находит токен по хешу и помечает его как отозванный
        с указанием причины отзыва.
        
        Args:
            admin_dal: DAL для работы с администраторами
            refresh_token: Refresh токен для отзыва
            reason: Причина отзыва токена
            
        Returns:
            bool: True если токен был отозван, False если не найден
        """
        try:
            token_hash = self.hash_token(refresh_token)
            db_token = await admin_dal.refresh_tokens.get_by_hash(token_hash)
            
            if db_token:
                await admin_dal.refresh_tokens.revoke_token(db_token, reason)
                return True
            return False
            
        except Exception:
            return False
    
    async def revoke_all_user_tokens(
        self, 
        admin_dal: AdminDAL, 
        user_id: int,
        exclude_token_hash: Optional[str] = None,
        reason: str = "logout"
    ) -> int:
        """
        Отзывает все токены пользователя.
        
        Полезно при выходе из всех устройств или смене пароля.
        Позволяет исключить определенный токен из отзыва.
        
        Args:
            admin_dal: DAL для работы с администраторами
            user_id: ID пользователя
            exclude_token_hash: Хеш токена, который исключается из отзыва
            reason: Причина отзыва токенов
            
        Returns:
            int: Количество отозванных токенов
        """
        return await admin_dal.refresh_tokens.revoke_user_tokens(
            user_id=user_id,
            exclude_token_hash=exclude_token_hash,
            reason=reason
        )
    
    async def get_user_token_stats(
        self, 
        admin_dal: AdminDAL, 
        user_id: int
    ) -> Dict[str, Any]:
        """
        Получает статистику токенов пользователя.
        
        Возвращает подробную статистику по токенам:
        общее количество, активные, просроченные, отозванные.
        
        Args:
            admin_dal: DAL для работы с администраторами
            user_id: ID пользователя
            
        Returns:
            Dict[str, Any]: Словарь со статистикой токенов
        """
        return await admin_dal.refresh_tokens.get_stats(user_id=user_id)
    
    async def cleanup_expired_tokens(
        self, 
        admin_dal: AdminDAL, 
        user_id: Optional[int] = None
    ) -> int:
        """
        Очищает просроченные токены.
        
        Удаляет токены, у которых expires_at <= текущее время.
        Может очищать токены конкретного пользователя или всех пользователей.
        
        Args:
            admin_dal: DAL для работы с администраторами
            user_id: ID пользователя для очистки (None для всех пользователей)
            
        Returns:
            int: Количество удаленных токенов
        """
        return await admin_dal.refresh_tokens.cleanup_expired_tokens(user_id=user_id) 