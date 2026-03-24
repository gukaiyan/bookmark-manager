"""
测试 Bookmark 数据模型
"""

import pytest
from bookmarks.models.bookmark import Bookmark


class TestBookmark:
    """Bookmark 模型测试"""

    def test_create_bookmark(self):
        """测试创建书签"""
        bookmark = Bookmark(
            url="https://example.com",
            title="Example Site",
        )

        assert bookmark.url == "https://example.com"
        assert bookmark.title == "Example Site"
        assert bookmark.tags == []
        assert bookmark.notes == ""
        assert bookmark.id  # ID 自动生成
        assert bookmark.created_at
        assert bookmark.updated_at

    def test_create_bookmark_with_tags(self):
        """测试创建带标签的书签"""
        bookmark = Bookmark(
            url="https://example.com",
            title="Example",
            tags=["web", "test"],
        )

        assert bookmark.tags == ["web", "test"]

    def test_short_id(self):
        """测试短 ID"""
        bookmark = Bookmark(url="https://example.com", title="Example")

        assert len(bookmark.short_id) == 8
        assert bookmark.short_id == bookmark.id[:8]

    def test_to_dict(self):
        """测试转换为字典"""
        bookmark = Bookmark(
            url="https://example.com",
            title="Example",
            tags=["test"],
        )

        data = bookmark.to_dict()

        assert isinstance(data, dict)
        assert data['url'] == "https://example.com"
        assert data['title'] == "Example"
        assert data['tags'] == ["test"]
        assert 'short_id' in data

    def test_from_dict(self):
        """测试从字典创建"""
        data = {
            'id': 'test-id-123',
            'url': 'https://example.com',
            'title': 'Example',
            'tags': ['test'],
            'notes': 'Test notes',
            'created_at': '2026-03-24T10:00:00Z',
            'updated_at': '2026-03-24T10:00:00Z',
        }

        bookmark = Bookmark.from_dict(data)

        assert bookmark.id == 'test-id-123'
        assert bookmark.url == 'https://example.com'
        assert bookmark.title == 'Example'
        assert bookmark.tags == ['test']

    def test_has_tag(self):
        """测试标签检查（不区分大小写）"""
        bookmark = Bookmark(
            url="https://example.com",
            title="Example",
            tags=["Python", "Web"],
        )

        assert bookmark.has_tag("python")
        assert bookmark.has_tag("Python")
        assert bookmark.has_tag("PYTHON")
        assert bookmark.has_tag("web")
        assert not bookmark.has_tag("java")

    def test_add_tags(self):
        """测试添加标签"""
        bookmark = Bookmark(
            url="https://example.com",
            title="Example",
            tags=["python"],
        )

        bookmark.add_tags("web", "tutorial")

        assert "python" in bookmark.tags
        assert "web" in bookmark.tags
        assert "tutorial" in bookmark.tags

    def test_add_duplicate_tags(self):
        """测试添加重复标签（应去重）"""
        bookmark = Bookmark(
            url="https://example.com",
            title="Example",
            tags=["python"],
        )

        bookmark.add_tags("Python", "web")

        # Python 和 python 视为相同，应去重
        assert bookmark.tags.count("python") == 1
        assert "web" in bookmark.tags

    def test_remove_tags(self):
        """测试移除标签"""
        bookmark = Bookmark(
            url="https://example.com",
            title="Example",
            tags=["python", "web", "tutorial"],
        )

        bookmark.remove_tags("web")

        assert "python" in bookmark.tags
        assert "web" not in bookmark.tags
        assert "tutorial" in bookmark.tags

    def test_set_tags(self):
        """测试设置标签（覆盖）"""
        bookmark = Bookmark(
            url="https://example.com",
            title="Example",
            tags=["python", "web"],
        )

        bookmark.set_tags(["java", "spring"])

        assert bookmark.tags == ["java", "spring"]
        assert "python" not in bookmark.tags

    def test_matches_query(self):
        """测试查询匹配"""
        bookmark = Bookmark(
            url="https://docs.python.org",
            title="Python Documentation",
            tags=["python", "docs"],
            notes="Official documentation",
        )

        # 标题匹配
        assert bookmark.matches_query("python")
        assert bookmark.matches_query("documentation")

        # URL 匹配
        assert bookmark.matches_query("docs.python.org")

        # 标签匹配
        assert bookmark.matches_query("docs")

        # 备注匹配
        assert bookmark.matches_query("official")

        # 不匹配
        assert not bookmark.matches_query("java")

    def test_matches_query_case_insensitive(self):
        """测试查询匹配（不区分大小写）"""
        bookmark = Bookmark(
            url="https://example.com",
            title="Python Tutorial",
            tags=["Python"],
        )

        assert bookmark.matches_query("python")
        assert bookmark.matches_query("PYTHON")
        assert bookmark.matches_query("Python")

    def test_str_representation(self):
        """测试字符串表示"""
        bookmark = Bookmark(
            url="https://example.com",
            title="Example",
        )

        str_repr = str(bookmark)

        assert bookmark.short_id in str_repr
        assert "Example" in str_repr
        assert "https://example.com" in str_repr
