from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from core.db.db_connector import db_connector
from auth.v1.admin.services.admin_service import AdminService
from auth.v1.admin.services.token_service import TokenService
from auth.v1.admin.dal.admin_dal import AdminDAL
from auth.v1.admin.dal.generic_refresh_token_dal import GenericRefreshTokenDAL
from models.admins import Admin, AdminRefreshToken


def get_db() -> Session:
    """
    Зависимость для получения сессии базы данных.
    
    Создает новую сессию SQLAlchemy для каждого запроса.
    Сессия автоматически закрывается после обработки запроса.
    
    Returns:
        Session: Сессия базы данных
    """
    return db_connector.get_session()


def get_admin_dal(db: Session = Depends(get_db)) -> AdminDAL:
    """
    Зависимость для получения AdminDAL.
    
    Создает экземпляр AdminDAL с переданной сессией базы данных.
    
    Args:
        db: Сессия базы данных
        
    Returns:
        AdminDAL: Экземпляр AdminDAL
    """
    return AdminDAL(db)


def get_admin_service(db: Session = Depends(get_db)) -> AdminService:
    """
    Зависимость для получения AdminService.
    
    Создает экземпляр AdminService с переданной сессией базы данных.
    
    Args:
        db: Сессия базы данных
        
    Returns:
        AdminService: Экземпляр AdminService
    """
    return AdminService(db)


def get_token_dal(db: Session = Depends(get_db)) -> GenericRefreshTokenDAL:
    """
    Зависимость для получения GenericRefreshTokenDAL.
    
    Создает экземпляр GenericRefreshTokenDAL для работы с refresh токенами
    администраторов с переданной сессией базы данных.
    
    Args:
        db: Сессия базы данных
        
    Returns:
        GenericRefreshTokenDAL: Экземпляр GenericRefreshTokenDAL для AdminRefreshToken
    """
    return GenericRefreshTokenDAL(db, AdminRefreshToken, "admin_id")


def get_token_service(
    token_dal: GenericRefreshTokenDAL = Depends(get_token_dal)
) -> TokenService:
    """
    Зависимость для получения TokenService.
    
    Создает экземпляр TokenService с переданным GenericRefreshTokenDAL.
    
    Args:
        token_dal: Экземпляр GenericRefreshTokenDAL
        
    Returns:
        TokenService: Экземпляр TokenService
    """
    return TokenService(token_dal)


def get_current_admin(
    admin_service: AdminService = Depends(get_admin_service),
    token_service: TokenService = Depends(get_token_service)
) -> Admin:
    """
    Зависимость для получения текущего аутентифицированного администратора.
    
    Извлекает токен из заголовка Authorization, валидирует его
    и возвращает соответствующего администратора.
    
    Args:
        admin_service: Сервис для работы с администраторами
        token_service: Сервис для работы с токенами
        
    Returns:
        Admin: Текущий аутентифицированный администратор
        
    Raises:
        HTTPException: Если токен недействителен или администратор не найден
    """
    # Получаем токен из заголовка Authorization
    token = token_service.get_token_from_header()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Токен доступа не предоставлен",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Валидируем токен и получаем payload
    payload = token_service.validate_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недействительный токен доступа",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Получаем ID администратора из payload
    admin_id = payload.get("sub")
    if not admin_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недействительный токен доступа",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Получаем администратора по ID
    admin = admin_service.get_admin_by_id(int(admin_id))
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Администратор не найден",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return admin


def get_current_super_admin(
    current_admin: Admin = Depends(get_current_admin)
) -> Admin:
    """
    Зависимость для получения текущего супер-администратора.
    
    Проверяет, что текущий администратор является супер-администратором.
    
    Args:
        current_admin: Текущий аутентифицированный администратор
        
    Returns:
        Admin: Текущий супер-администратор
        
    Raises:
        HTTPException: Если администратор не является супер-администратором
    """
    if not current_admin.is_super_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав. Требуются права супер-администратора"
        )
    
    return current_admin
