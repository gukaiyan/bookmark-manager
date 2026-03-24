"""
UUID 生成和处理工具
"""

import uuid


def generate_id() -> str:
    """
    生成唯一 ID (UUID4)

    Returns:
        str: UUID 字符串
    """
    return str(uuid.uuid4())


def get_short_id(full_id: str) -> str:
    """
    从完整 UUID 获取短 ID（前 8 位）

    Args:
        full_id: 完整的 UUID 字符串

    Returns:
        str: 短 ID（前 8 位）
    """
    return full_id[:8] if full_id else ""


def is_valid_uuid(uuid_string: str) -> bool:
    """
    验证字符串是否为有效的 UUID

    Args:
        uuid_string: 待验证的字符串

    Returns:
        bool: 是否为有效 UUID
    """
    try:
        uuid.UUID(uuid_string)
        return True
    except (ValueError, AttributeError, TypeError):
        return False
