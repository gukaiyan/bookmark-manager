"""
日期时间处理工具
"""

from datetime import datetime, timezone
from typing import Optional


def get_current_timestamp() -> str:
    """
    获取当前时间的 ISO 8601 格式字符串（UTC）

    Returns:
        str: ISO 8601 格式时间字符串，如 "2026-03-24T10:30:00Z"
    """
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')


def parse_timestamp(timestamp_str: str) -> Optional[datetime]:
    """
    解析 ISO 8601 时间字符串为 datetime 对象

    Args:
        timestamp_str: ISO 8601 格式时间字符串

    Returns:
        datetime: datetime 对象，解析失败返回 None
    """
    try:
        # 移除末尾的 Z 并解析
        clean_str = timestamp_str.rstrip('Z')
        return datetime.fromisoformat(clean_str)
    except (ValueError, AttributeError):
        return None


def format_timestamp(timestamp_str: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    格式化时间字符串为指定格式

    Args:
        timestamp_str: ISO 8601 格式时间字符串
        format_str: 目标格式字符串

    Returns:
        str: 格式化后的时间字符串，解析失败返回原字符串
    """
    dt = parse_timestamp(timestamp_str)
    if dt:
        return dt.strftime(format_str)
    return timestamp_str


def format_date_only(timestamp_str: str) -> str:
    """
    只格式化日期部分（YYYY-MM-DD）

    Args:
        timestamp_str: ISO 8601 格式时间字符串

    Returns:
        str: 日期字符串
    """
    return format_timestamp(timestamp_str, "%Y-%m-%d")
