"""
书签管理器核心类
"""

from typing import List, Optional, Dict, Any
from bookmarks.models.bookmark import Bookmark
from bookmarks.storage.base import StorageBackend
from bookmarks.core.search import SearchEngine
from bookmarks.core.validators import (
    validate_url,
    normalize_url,
    normalize_tags,
    validate_bookmark_data,
    sanitize_text,
)


class BookmarkManager:
    """
    书签管理核心类

    提供高级书签管理功能
    """

    def __init__(self, storage: StorageBackend):
        """
        初始化书签管理器

        Args:
            storage: 存储后端实例
        """
        self.storage = storage
        self.search_engine = SearchEngine()

    def add_bookmark(
        self,
        url: str,
        title: Optional[str] = None,
        tags: Optional[List[str]] = None,
        notes: str = "",
        force: bool = False
    ) -> Bookmark:
        """
        添加书签

        Args:
            url: 书签 URL
            title: 标题（默认使用 URL）
            tags: 标签列表
            notes: 备注信息
            force: 是否强制添加（即使 URL 已存在）

        Returns:
            Bookmark: 创建的书签对象

        Raises:
            ValueError: URL 格式无效或已存在（非强制模式）
        """
        # 规范化 URL
        url = normalize_url(url)

        # 使用 URL 作为默认标题
        if not title:
            title = url

        # 清理标题和备注
        title = sanitize_text(title, max_length=500)
        notes = sanitize_text(notes, max_length=2000)

        # 验证数据
        is_valid, error_msg = validate_bookmark_data(url, title)
        if not is_valid:
            raise ValueError(error_msg)

        # 检查重复（除非强制添加）
        if not force:
            existing = self.storage.find_by_url(url)
            if existing:
                raise ValueError(
                    f"URL 已存在（ID: {existing.short_id}）\n"
                    f"使用 --force 强制添加或使用 edit 命令更新"
                )

        # 规范化标签
        normalized_tags = normalize_tags(tags or [])

        # 创建书签
        bookmark = Bookmark(
            url=url,
            title=title,
            tags=normalized_tags,
            notes=notes
        )

        # 保存到存储
        self.storage.add(bookmark)

        return bookmark

    def get_bookmark(self, bookmark_id: str) -> Optional[Bookmark]:
        """
        获取书签（支持短 ID）

        Args:
            bookmark_id: 完整 ID 或短 ID（前 8 位）

        Returns:
            Bookmark: 书签对象，不存在返回 None

        Raises:
            ValueError: 短 ID 匹配多个书签
        """
        # 如果是短 ID，查找匹配的完整 ID
        if len(bookmark_id) == 8:
            all_bookmarks = self.storage.get_all()
            matches = [b for b in all_bookmarks if b.id.startswith(bookmark_id)]

            if len(matches) == 0:
                return None
            elif len(matches) > 1:
                raise ValueError(
                    f"短 ID '{bookmark_id}' 匹配多个书签:\n" +
                    '\n'.join(f"  - {b.short_id}: {b.title}" for b in matches) +
                    "\n请使用更长的 ID"
                )
            else:
                return matches[0]

        return self.storage.get(bookmark_id)

    def update_bookmark(
        self,
        bookmark_id: str,
        title: Optional[str] = None,
        url: Optional[str] = None,
        tags: Optional[List[str]] = None,
        add_tags: Optional[List[str]] = None,
        remove_tags: Optional[List[str]] = None,
        notes: Optional[str] = None
    ) -> Bookmark:
        """
        更新书签

        Args:
            bookmark_id: 书签 ID
            title: 新标题
            url: 新 URL
            tags: 新标签（会覆盖原有标签）
            add_tags: 添加标签（保留原有标签）
            remove_tags: 移除标签
            notes: 新备注

        Returns:
            Bookmark: 更新后的书签

        Raises:
            ValueError: 书签不存在或数据无效
        """
        bookmark = self.get_bookmark(bookmark_id)
        if not bookmark:
            raise ValueError(f"未找到 ID 为 '{bookmark_id}' 的书签")

        # 更新标题
        if title is not None:
            title = sanitize_text(title, max_length=500)
            if not title:
                raise ValueError("标题不能为空")
            bookmark.title = title

        # 更新 URL
        if url is not None:
            url = normalize_url(url)
            if not validate_url(url):
                raise ValueError(f"无效的 URL: {url}")
            bookmark.url = url

        # 更新标签
        if tags is not None:
            # 完全覆盖
            bookmark.set_tags(normalize_tags(tags))
        else:
            # 增量更新
            if add_tags:
                bookmark.add_tags(*normalize_tags(add_tags))
            if remove_tags:
                bookmark.remove_tags(*normalize_tags(remove_tags))

        # 更新备注
        if notes is not None:
            bookmark.notes = sanitize_text(notes, max_length=2000)

        # 保存更新
        self.storage.update(bookmark)

        return bookmark

    def delete_bookmark(self, bookmark_id: str) -> Bookmark:
        """
        删除书签

        Args:
            bookmark_id: 书签 ID

        Returns:
            Bookmark: 被删除的书签

        Raises:
            ValueError: 书签不存在
        """
        bookmark = self.get_bookmark(bookmark_id)
        if not bookmark:
            raise ValueError(f"未找到 ID 为 '{bookmark_id}' 的书签")

        success = self.storage.delete(bookmark.id)
        if not success:
            raise ValueError(f"删除书签失败: {bookmark_id}")

        return bookmark

    def search_bookmarks(
        self,
        query: str,
        search_in: Optional[List[str]] = None
    ) -> List[Bookmark]:
        """
        搜索书签

        Args:
            query: 搜索关键词
            search_in: 搜索范围 ['title', 'url', 'tags', 'notes']

        Returns:
            list: 匹配的书签列表（按相关性排序）
        """
        all_bookmarks = self.storage.get_all()
        return self.search_engine.search(all_bookmarks, query, search_in)

    def list_bookmarks(
        self,
        tags: Optional[List[str]] = None,
        sort_by: str = 'created_at',
        reverse: bool = True,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[Bookmark]:
        """
        列出书签

        Args:
            tags: 标签过滤（OR 关系）
            sort_by: 排序字段
            reverse: 是否倒序
            limit: 限制数量
            offset: 跳过数量

        Returns:
            list: 书签列表
        """
        bookmarks = self.storage.get_all()

        # 标签过滤
        if tags:
            normalized_tags = normalize_tags(tags)
            bookmarks = self.search_engine.filter_by_tags(
                bookmarks, normalized_tags, match_all=False
            )

        # 排序
        bookmarks = self.search_engine.sort_bookmarks(bookmarks, sort_by, reverse)

        # 分页
        if offset:
            bookmarks = bookmarks[offset:]
        if limit:
            bookmarks = bookmarks[:limit]

        return bookmarks

    def get_all_tags(self) -> Dict[str, int]:
        """
        获取所有标签及使用次数

        Returns:
            dict: {tag_name: count} 字典
        """
        tag_counts = {}
        for bookmark in self.storage.get_all():
            for tag in bookmark.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        return tag_counts

    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息

        Returns:
            dict: 统计数据
        """
        bookmarks = self.storage.get_all()

        if not bookmarks:
            return {
                'total_bookmarks': 0,
                'total_tags': 0,
                'avg_tags_per_bookmark': 0,
                'earliest_bookmark': None,
                'latest_bookmark': None,
                'top_tags': []
            }

        tag_counts = self.get_all_tags()
        total_tag_usages = sum(len(b.tags) for b in bookmarks)

        sorted_by_time = sorted(bookmarks, key=lambda b: b.created_at)

        return {
            'total_bookmarks': len(bookmarks),
            'total_tags': len(tag_counts),
            'avg_tags_per_bookmark': total_tag_usages / len(bookmarks),
            'earliest_bookmark': sorted_by_time[0],
            'latest_bookmark': sorted_by_time[-1],
            'top_tags': sorted(
                tag_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
        }

    def find_by_url(self, url: str) -> Optional[Bookmark]:
        """
        通过 URL 查找书签

        Args:
            url: URL 地址

        Returns:
            Bookmark: 找到的书签，不存在返回 None
        """
        url = normalize_url(url)
        return self.storage.find_by_url(url)

    def count(self) -> int:
        """
        获取书签总数

        Returns:
            int: 书签数量
        """
        return self.storage.count()
