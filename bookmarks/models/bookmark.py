"""
书签数据模型
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any

from bookmarks.utils.id_generator import generate_id, get_short_id
from bookmarks.utils.datetime_helper import get_current_timestamp


@dataclass
class Bookmark:
    """
    书签数据模型

    Attributes:
        url: 书签 URL
        title: 书签标题
        tags: 标签列表
        notes: 备注信息
        id: 唯一标识符（UUID）
        created_at: 创建时间（ISO 8601 格式）
        updated_at: 更新时间（ISO 8601 格式）
    """

    url: str
    title: str
    tags: List[str] = field(default_factory=list)
    notes: str = ""
    id: str = field(default_factory=generate_id)
    created_at: str = field(default_factory=get_current_timestamp)
    updated_at: str = field(default_factory=get_current_timestamp)

    @property
    def short_id(self) -> str:
        """返回短 ID（前 8 位）"""
        return get_short_id(self.id)

    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典（用于序列化）

        Returns:
            dict: 包含所有字段的字典
        """
        data = asdict(self)
        data['short_id'] = self.short_id
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Bookmark':
        """
        从字典创建 Bookmark 实例（反序列化）

        Args:
            data: 字典数据

        Returns:
            Bookmark: Bookmark 实例
        """
        # 移除可能存在的派生字段
        clean_data = {k: v for k, v in data.items() if k != 'short_id'}
        return cls(**clean_data)

    def update_timestamp(self) -> None:
        """更新修改时间为当前时间"""
        self.updated_at = get_current_timestamp()

    def has_tag(self, tag: str) -> bool:
        """
        检查是否包含指定标签（不区分大小写）

        Args:
            tag: 标签名

        Returns:
            bool: 是否包含该标签
        """
        return tag.lower() in [t.lower() for t in self.tags]

    def add_tags(self, *tags: str) -> None:
        """
        添加标签（去重，不区分大小写）

        Args:
            *tags: 要添加的标签
        """
        for tag in tags:
            if tag and not self.has_tag(tag):
                self.tags.append(tag.lower())
        self.update_timestamp()

    def remove_tags(self, *tags: str) -> None:
        """
        移除标签（不区分大小写）

        Args:
            *tags: 要移除的标签
        """
        tags_lower = [t.lower() for t in tags]
        original_count = len(self.tags)
        self.tags = [t for t in self.tags if t.lower() not in tags_lower]

        if len(self.tags) < original_count:
            self.update_timestamp()

    def set_tags(self, tags: List[str]) -> None:
        """
        设置标签（覆盖原有标签）

        Args:
            tags: 新的标签列表
        """
        self.tags = [t.lower() for t in tags if t]
        self.update_timestamp()

    def matches_query(self, query: str) -> bool:
        """
        检查书签是否匹配查询关键词（不区分大小写）

        在标题、URL、标签中搜索

        Args:
            query: 查询关键词

        Returns:
            bool: 是否匹配
        """
        query_lower = query.lower()

        # 在标题中搜索
        if query_lower in self.title.lower():
            return True

        # 在 URL 中搜索
        if query_lower in self.url.lower():
            return True

        # 在标签中搜索
        for tag in self.tags:
            if query_lower in tag.lower():
                return True

        # 在备注中搜索
        if query_lower in self.notes.lower():
            return True

        return False

    def __str__(self) -> str:
        """字符串表示"""
        return f"[{self.short_id}] {self.title} - {self.url}"

    def __repr__(self) -> str:
        """调试表示"""
        return (
            f"Bookmark(id={self.short_id}, title='{self.title}', "
            f"url='{self.url}', tags={self.tags})"
        )
