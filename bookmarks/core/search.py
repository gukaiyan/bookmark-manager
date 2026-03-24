"""
书签搜索引擎
"""

from typing import List, Optional
from bookmarks.models.bookmark import Bookmark


class SearchEngine:
    """
    书签搜索引擎

    支持模糊搜索和相关性排序
    """

    def search(
        self,
        bookmarks: List[Bookmark],
        query: str,
        search_in: Optional[List[str]] = None
    ) -> List[Bookmark]:
        """
        搜索书签

        Args:
            bookmarks: 书签列表
            query: 搜索关键词
            search_in: 搜索范围（默认 ['title', 'url', 'tags', 'notes']）

        Returns:
            list: 匹配的书签列表（按相关性排序）
        """
        if not query:
            return bookmarks

        if search_in is None:
            search_in = ['title', 'url', 'tags', 'notes']

        query_lower = query.lower()

        # 计算每个书签的相关性得分
        scored_results = []
        for bookmark in bookmarks:
            score = self._calculate_score(bookmark, query_lower, search_in)
            if score > 0:
                scored_results.append((bookmark, score))

        # 按相关性得分排序（得分高的在前）
        scored_results.sort(key=lambda x: x[1], reverse=True)

        return [bookmark for bookmark, score in scored_results]

    def _calculate_score(
        self,
        bookmark: Bookmark,
        query: str,
        search_in: List[str]
    ) -> float:
        """
        计算书签的相关性得分

        评分规则:
        - 完全匹配（标题或标签）: 20 分
        - 标题开头匹配: 15 分
        - 标题包含: 10 分
        - 标签完全匹配: 12 分
        - 标签部分匹配: 8 分
        - URL 包含: 5 分
        - 备注包含: 3 分

        Args:
            bookmark: 书签对象
            query: 搜索关键词（已转小写）
            search_in: 搜索范围

        Returns:
            float: 相关性得分
        """
        score = 0.0

        # 在标题中搜索
        if 'title' in search_in:
            title_lower = bookmark.title.lower()

            if query == title_lower:
                score += 20  # 完全匹配
            elif title_lower.startswith(query):
                score += 15  # 开头匹配
            elif query in title_lower:
                score += 10  # 包含匹配

        # 在标签中搜索
        if 'tags' in search_in:
            for tag in bookmark.tags:
                tag_lower = tag.lower()
                if query == tag_lower:
                    score += 12  # 完全匹配
                elif query in tag_lower:
                    score += 8  # 部分匹配

        # 在 URL 中搜索
        if 'url' in search_in:
            url_lower = bookmark.url.lower()
            if query in url_lower:
                score += 5

        # 在备注中搜索
        if 'notes' in search_in:
            notes_lower = bookmark.notes.lower()
            if query in notes_lower:
                score += 3

        return score

    def filter_by_tags(
        self,
        bookmarks: List[Bookmark],
        tags: List[str],
        match_all: bool = False
    ) -> List[Bookmark]:
        """
        按标签筛选书签

        Args:
            bookmarks: 书签列表
            tags: 标签列表
            match_all: True 表示必须包含所有标签（AND），False 表示包含任一标签（OR）

        Returns:
            list: 筛选后的书签列表
        """
        if not tags:
            return bookmarks

        filtered = []

        for bookmark in bookmarks:
            if match_all:
                # 必须包含所有标签
                if all(bookmark.has_tag(tag) for tag in tags):
                    filtered.append(bookmark)
            else:
                # 包含任一标签即可
                if any(bookmark.has_tag(tag) for tag in tags):
                    filtered.append(bookmark)

        return filtered

    def sort_bookmarks(
        self,
        bookmarks: List[Bookmark],
        sort_by: str = 'created_at',
        reverse: bool = True
    ) -> List[Bookmark]:
        """
        对书签排序

        Args:
            bookmarks: 书签列表
            sort_by: 排序字段（created_at, updated_at, title, url）
            reverse: 是否倒序

        Returns:
            list: 排序后的书签列表
        """
        sort_key_map = {
            'created_at': lambda b: b.created_at,
            'updated_at': lambda b: b.updated_at,
            'title': lambda b: b.title.lower(),
            'url': lambda b: b.url.lower(),
        }

        if sort_by not in sort_key_map:
            raise ValueError(f"无效的排序字段: {sort_by}")

        return sorted(bookmarks, key=sort_key_map[sort_by], reverse=reverse)
