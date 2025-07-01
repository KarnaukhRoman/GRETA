# https://github.com/mahenzon/ri-sdk-python-wrapper/blob/master/ri_sdk_codegen/utils/case_converter.py

import re


def camel_case_to_snake_case(name: str) -> str:
    """
    Конвертирует строку из camelCase в snake_case.
    
    Преобразует строки вида "camelCase" в "camel_case".
    Используется для автоматического преобразования имен полей
    между JavaScript/Python и SQL стилями именования.
    
    Args:
        name: Строка в camelCase формате
        
    Returns:
        str: Строка в snake_case формате
        
    Examples:
        >>> camel_case_to_snake_case("firstName")
        'first_name'
        >>> camel_case_to_snake_case("userID")
        'user_id'
        >>> camel_case_to_snake_case("createdAt")
        'created_at'
    """
    # Используем регулярное выражение для поиска заглавных букв
    # и добавления подчеркивания перед ними
    s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    # Обрабатываем случаи с аббревиатурами (например, ID, URL)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()