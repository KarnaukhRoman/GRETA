from fastapi import Depends, HTTPException, status
from auth.v1.admin.services.auth_services import AuthService
from auth.v1.admin.schemas.schemas import AdminUserDataFromToken


def get_auth_service() -> AuthService:
    """Dependency для получения AuthService"""
    return AuthService()


async def get_current_admin(
    current_user: AdminUserDataFromToken = Depends(get_auth_service().get_current_user)
) -> AdminUserDataFromToken:
    """
    Зависимость для получения текущего администратора.
    Проверяет только валидность токена, не проверяет права.
    
    Returns:
        AdminUserDataFromToken: Данные текущего администратора
        
    Raises:
        HTTPException: Если токен невалиден или пользователь не найден
    """
    return current_user


async def require_admin(
    current_user: AdminUserDataFromToken = Depends(get_current_admin)
) -> AdminUserDataFromToken:
    """
    Зависимость для проверки, что пользователь является администратором.
    
    Args:
        current_user: Текущий пользователь из токена
        
    Returns:
        AdminUserDataFromToken: Данные администратора
        
    Raises:
        HTTPException: Если пользователь не является администратором
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Administrator privileges required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user


async def require_super_admin(
    current_user: AdminUserDataFromToken = Depends(require_admin)
) -> AdminUserDataFromToken:
    """
    Зависимость для проверки, что пользователь является супер-администратором.
    Включает проверку обычных прав администратора.
    
    Args:
        current_user: Текущий администратор
        
    Returns:
        AdminUserDataFromToken: Данные супер-администратора
        
    Raises:
        HTTPException: Если пользователь не является супер-администратором
    """
    if not current_user.is_super_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Super administrator privileges required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user 