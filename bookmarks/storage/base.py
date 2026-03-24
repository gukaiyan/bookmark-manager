"""
存储后端抽象接口
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from bookmarks.models.bookmark import Bookmark


class StorageBackend(ABC):
    """
    存储后端抽象基类

    定义所有存储实现必须遵循的接口
    """

    @abstractmethod
    def add(self, bookmark: Bookmark) -> None:
        """
        添加书签

        Args:
            bookmark: Bookmark 对象

        Raises:
            Exception: 添加失败时抛出异常
        """
        pass

    @abstractmethod
    def get(self, bookmark_id: str) -> Optional[Bookmark]:
        """
        获取单个书签

        Args:
            bookmark_id: 书签 ID

        Returns:
            Bookmark: 找到的书签对象，不存在返回 None
        """
        pass

    @abstractmethod
    def get_all(self) -> List[Bookmark]:
        """
        获取所有书签

        Returns:
            list: 书签列表
        """
        pass

    @abstractmethod
    def update(self, bookmark: Bookmark) -> None:
        """
        更新书签

        Args:
            bookmark: 更新后的 Bookmark 对象

        Raises:
            ValueError: 书签不存在时抛出异常
        """
        pass

    @abstractmethod
    def delete(self, bookmark_id: str) -> bool:
        """
        删除书签

        Args:
            bookmark_id: 书签 ID

        Returns:
            bool: 删除成功返回 True，书签不存在返回 False
        """
        pass

    @abstractmethod
    def exists(self, bookmark_id: str) -> bool:
        """
        检查书签是否存在

        Args:
            bookmark_id: 书签 ID

        Returns:
            bool: 存在返回 True
        """
        pass

    @abstractmethod
    def count(self) -> int:
        """
        获取书签总数

        Returns:
            int: 书签数量
        """
        pass
