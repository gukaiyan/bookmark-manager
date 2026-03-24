"""
数据验证工具
"""

from typing import List
import validators as validator_lib


def validate_url(url: str) -> bool:
    """
    验证 URL 格式是否有效

    Args:
        url: URL 字符串

    Returns:
        bool: URL 有效返回 True
    """
    if not url:
        return False

    # 使用 validators 库验证
    result = validator_lib.url(url)
    return result is True


def normalize_url(url: str) -> str:
    """
    规范化 URL（移除末尾斜杠等）

    Args:
        url: 原始 URL

    Returns:
        str: 规范化后的 URL
    """
    if not url:
        return url

    # 移除末尾的斜杠（除非是根路径）
    if url.endswith('/') and url.count('/') > 2:
        url = url.rstrip('/')

    return url


def normalize_tags(tags: List[str]) -> List[str]:
    """
    规范化标签列表

    - 转换为小写
    - 去除空白
    - 去重
    - 移除空标签

    Args:
        tags: 原始标签列表

    Returns:
        list: 规范化后的标签列表
    """
    if not tags:
        return []

    normalized = []
    seen = set()

    for tag in tags:
        if not tag:
            continue

        # 转换为小写并去除首尾空白
        clean_tag = tag.strip().lower()

        if clean_tag and clean_tag not in seen:
            normalized.append(clean_tag)
            seen.add(clean_tag)

    return normalized


def validate_bookmark_data(url: str, title: str) -> tuple[bool, str]:
    """
    验证书签数据的有效性

    Args:
        url: URL 地址
        title: 标题

    Returns:
        tuple: (是否有效, 错误信息)
    """
    # 检查 URL
    if not url:
        return False, "URL 不能为空"

    if not validate_url(url):
        return False, f"无效的 URL 格式: {url}"

    # 检查标题
    if not title:
        return False, "标题不能为空"

    if len(title) > 500:
        return False, "标题过长（最多 500 字符）"

    return True, ""


def sanitize_text(text: str, max_length: int = None) -> str:
    """
    清理文本（移除多余空白等）

    Args:
        text: 原始文本
        max_length: 最大长度限制

    Returns:
        str: 清理后的文本
    """
    if not text:
        return ""

    # 移除首尾空白
    cleaned = text.strip()

    # 压缩内部多个空格为一个
    cleaned = ' '.join(cleaned.split())

    # 长度限制
    if max_length and len(cleaned) > max_length:
        cleaned = cleaned[:max_length]

    return cleaned
