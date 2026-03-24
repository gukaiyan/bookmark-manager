"""
测试书签管理器
"""

import pytest
from bookmarks.models.bookmark import Bookmark
from bookmarks.core.manager import BookmarkManager


class TestBookmarkManager:
    """BookmarkManager 测试"""

    @pytest.fixture
    def manager(self, temp_storage):
        """书签管理器实例"""
        return BookmarkManager(temp_storage)

    def test_add_bookmark(self, manager):
        """测试添加书签"""
        bookmark = manager.add_bookmark(
            url="https://example.com",
            title="Example Site",
            tags=["test", "demo"],
        )

        assert bookmark.url == "https://example.com"
        assert bookmark.title == "Example Site"
        assert "test" in bookmark.tags
        assert "demo" in bookmark.tags

    def test_add_bookmark_with_default_title(self, manager):
        """测试添加书签（默认标题）"""
        bookmark = manager.add_bookmark(url="https://example.com")

        assert bookmark.title == "https://example.com"

    def test_add_bookmark_normalize_url(self, manager):
        """测试 URL 规范化"""
        bookmark = manager.add_bookmark(
            url="https://example.com/path/",
            title="Test"
        )

        assert bookmark.url == "https://example.com/path"

    def test_add_bookmark_normalize_tags(self, manager):
        """测试标签规范化"""
        bookmark = manager.add_bookmark(
            url="https://example.com",
            title="Test",
            tags=["Python", "WEB", "Python"],  # 重复和大小写
        )

        assert bookmark.tags == ["python", "web"]

    def test_add_bookmark_invalid_url(self, manager):
        """测试添加无效 URL"""
        with pytest.raises(ValueError, match="无效的 URL"):
            manager.add_bookmark(url="not a url", title="Test")

    def test_add_bookmark_duplicate_url(self, manager):
        """测试重复 URL（不强制）"""
        manager.add_bookmark(url="https://example.com", title="First")

        with pytest.raises(ValueError, match="URL 已存在"):
            manager.add_bookmark(url="https://example.com", title="Second")

    def test_add_bookmark_duplicate_url_force(self, manager):
        """测试重复 URL（强制添加）"""
        manager.add_bookmark(url="https://example.com", title="First")
        bookmark2 = manager.add_bookmark(
            url="https://example.com",
            title="Second",
            force=True
        )

        assert bookmark2.title == "Second"
        assert manager.count() == 2

    def test_get_bookmark_by_full_id(self, manager):
        """测试通过完整 ID 获取"""
        bookmark = manager.add_bookmark(
            url="https://example.com",
            title="Test"
        )

        retrieved = manager.get_bookmark(bookmark.id)

        assert retrieved is not None
        assert retrieved.id == bookmark.id

    def test_get_bookmark_by_short_id(self, manager):
        """测试通过短 ID 获取"""
        bookmark = manager.add_bookmark(
            url="https://example.com",
            title="Test"
        )

        retrieved = manager.get_bookmark(bookmark.short_id)

        assert retrieved is not None
        assert retrieved.id == bookmark.id

    def test_get_bookmark_not_found(self, manager):
        """测试获取不存在的书签"""
        result = manager.get_bookmark("nonexistent")

        assert result is None

    def test_update_bookmark_title(self, manager):
        """测试更新标题"""
        bookmark = manager.add_bookmark(
            url="https://example.com",
            title="Original"
        )

        updated = manager.update_bookmark(
            bookmark.short_id,
            title="Updated"
        )

        assert updated.title == "Updated"

    def test_update_bookmark_add_tags(self, manager):
        """测试添加标签"""
        bookmark = manager.add_bookmark(
            url="https://example.com",
            title="Test",
            tags=["python"]
        )

        updated = manager.update_bookmark(
            bookmark.short_id,
            add_tags=["web", "tutorial"]
        )

        assert "python" in updated.tags
        assert "web" in updated.tags
        assert "tutorial" in updated.tags

    def test_update_bookmark_remove_tags(self, manager):
        """测试移除标签"""
        bookmark = manager.add_bookmark(
            url="https://example.com",
            title="Test",
            tags=["python", "web", "tutorial"]
        )

        updated = manager.update_bookmark(
            bookmark.short_id,
            remove_tags=["web"]
        )

        assert "python" in updated.tags
        assert "web" not in updated.tags
        assert "tutorial" in updated.tags

    def test_update_bookmark_set_tags(self, manager):
        """测试设置标签（覆盖）"""
        bookmark = manager.add_bookmark(
            url="https://example.com",
            title="Test",
            tags=["python", "web"]
        )

        updated = manager.update_bookmark(
            bookmark.short_id,
            tags=["java", "spring"]
        )

        assert updated.tags == ["java", "spring"]
        assert "python" not in updated.tags

    def test_update_bookmark_not_found(self, manager):
        """测试更新不存在的书签"""
        with pytest.raises(ValueError, match="未找到"):
            manager.update_bookmark("nonexistent", title="New")

    def test_delete_bookmark(self, manager):
        """测试删除书签"""
        bookmark = manager.add_bookmark(
            url="https://example.com",
            title="Test"
        )

        deleted = manager.delete_bookmark(bookmark.short_id)

        assert deleted.id == bookmark.id
        assert manager.get_bookmark(bookmark.id) is None

    def test_delete_bookmark_not_found(self, manager):
        """测试删除不存在的书签"""
        with pytest.raises(ValueError, match="未找到"):
            manager.delete_bookmark("nonexistent")

    def test_search_bookmarks(self, manager):
        """测试搜索"""
        manager.add_bookmark(
            url="https://docs.python.org",
            title="Python Docs",
            tags=["python"]
        )
        manager.add_bookmark(
            url="https://github.com",
            title="GitHub",
            tags=["tools"]
        )

        results = manager.search_bookmarks("python")

        assert len(results) == 1
        assert results[0].title == "Python Docs"

    def test_list_bookmarks(self, manager):
        """测试列出书签"""
        manager.add_bookmark(url="https://example1.com", title="First")
        manager.add_bookmark(url="https://example2.com", title="Second")

        bookmarks = manager.list_bookmarks()

        assert len(bookmarks) == 2

    def test_list_bookmarks_with_tag_filter(self, manager):
        """测试标签过滤"""
        manager.add_bookmark(
            url="https://example1.com",
            title="First",
            tags=["python"]
        )
        manager.add_bookmark(
            url="https://example2.com",
            title="Second",
            tags=["java"]
        )

        bookmarks = manager.list_bookmarks(tags=["python"])

        assert len(bookmarks) == 1
        assert bookmarks[0].title == "First"

    def test_list_bookmarks_sort_by_title(self, manager):
        """测试按标题排序"""
        manager.add_bookmark(url="https://b.com", title="B Site")
        manager.add_bookmark(url="https://a.com", title="A Site")

        bookmarks = manager.list_bookmarks(sort_by='title', reverse=False)

        assert bookmarks[0].title == "A Site"
        assert bookmarks[1].title == "B Site"

    def test_list_bookmarks_with_limit(self, manager):
        """测试限制数量"""
        for i in range(5):
            manager.add_bookmark(
                url=f"https://example{i}.com",
                title=f"Site {i}"
            )

        bookmarks = manager.list_bookmarks(limit=3)

        assert len(bookmarks) == 3

    def test_get_all_tags(self, manager):
        """测试获取所有标签"""
        manager.add_bookmark(
            url="https://example1.com",
            title="First",
            tags=["python", "web"]
        )
        manager.add_bookmark(
            url="https://example2.com",
            title="Second",
            tags=["python", "tutorial"]
        )

        tags = manager.get_all_tags()

        assert tags["python"] == 2
        assert tags["web"] == 1
        assert tags["tutorial"] == 1

    def test_get_statistics(self, manager):
        """测试统计信息"""
        manager.add_bookmark(
            url="https://example1.com",
            title="First",
            tags=["python"]
        )
        manager.add_bookmark(
            url="https://example2.com",
            title="Second",
            tags=["web"]
        )

        stats = manager.get_statistics()

        assert stats['total_bookmarks'] == 2
        assert stats['total_tags'] == 2
        assert stats['avg_tags_per_bookmark'] == 1.0
        assert stats['earliest_bookmark'] is not None
        assert stats['latest_bookmark'] is not None
        assert len(stats['top_tags']) <= 5

    def test_find_by_url(self, manager):
        """测试通过 URL 查找"""
        manager.add_bookmark(
            url="https://example.com/path/",
            title="Test"
        )

        # 应该能找到（URL 规范化）
        found = manager.find_by_url("https://example.com/path")

        assert found is not None
        assert found.title == "Test"

    def test_count(self, manager):
        """测试计数"""
        assert manager.count() == 0

        manager.add_bookmark(url="https://example1.com", title="First")
        manager.add_bookmark(url="https://example2.com", title="Second")

        assert manager.count() == 2
