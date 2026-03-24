"""
测试存储层
"""

import pytest
from pathlib import Path

from bookmarks.models.bookmark import Bookmark
from bookmarks.storage.json_storage import JSONStorage


class TestJSONStorage:
    """JSONStorage 测试"""

    def test_init_creates_data_file(self, temp_data_dir):
        """测试初始化创建数据文件"""
        data_file = temp_data_dir / 'bookmarks.json'
        storage = JSONStorage(str(data_file))

        assert data_file.exists()
        assert (temp_data_dir / 'backups').exists()

    def test_add_bookmark(self, temp_storage, sample_bookmark):
        """测试添加书签"""
        temp_storage.add(sample_bookmark)

        assert temp_storage.count() == 1

        # 验证可以读取
        retrieved = temp_storage.get(sample_bookmark.id)
        assert retrieved is not None
        assert retrieved.url == sample_bookmark.url
        assert retrieved.title == sample_bookmark.title

    def test_get_bookmark(self, temp_storage, sample_bookmark):
        """测试获取书签"""
        temp_storage.add(sample_bookmark)

        bookmark = temp_storage.get(sample_bookmark.id)

        assert bookmark is not None
        assert bookmark.id == sample_bookmark.id
        assert bookmark.url == sample_bookmark.url

    def test_get_nonexistent_bookmark(self, temp_storage):
        """测试获取不存在的书签"""
        bookmark = temp_storage.get("nonexistent-id")

        assert bookmark is None

    def test_get_all_bookmarks(self, temp_storage, sample_bookmarks):
        """测试获取所有书签"""
        for bookmark in sample_bookmarks:
            temp_storage.add(bookmark)

        all_bookmarks = temp_storage.get_all()

        assert len(all_bookmarks) == len(sample_bookmarks)
        assert all(isinstance(b, Bookmark) for b in all_bookmarks)

    def test_update_bookmark(self, temp_storage, sample_bookmark):
        """测试更新书签"""
        temp_storage.add(sample_bookmark)

        # 修改书签
        sample_bookmark.title = "Updated Title"
        sample_bookmark.add_tags("new-tag")

        temp_storage.update(sample_bookmark)

        # 验证更新
        updated = temp_storage.get(sample_bookmark.id)
        assert updated.title == "Updated Title"
        assert "new-tag" in updated.tags

    def test_update_nonexistent_bookmark(self, temp_storage):
        """测试更新不存在的书签"""
        bookmark = Bookmark(url="https://example.com", title="Test")

        with pytest.raises(ValueError, match="书签不存在"):
            temp_storage.update(bookmark)

    def test_delete_bookmark(self, temp_storage, sample_bookmark):
        """测试删除书签"""
        temp_storage.add(sample_bookmark)

        result = temp_storage.delete(sample_bookmark.id)

        assert result is True
        assert temp_storage.count() == 0
        assert temp_storage.get(sample_bookmark.id) is None

    def test_delete_nonexistent_bookmark(self, temp_storage):
        """测试删除不存在的书签"""
        result = temp_storage.delete("nonexistent-id")

        assert result is False

    def test_exists(self, temp_storage, sample_bookmark):
        """测试检查书签是否存在"""
        assert not temp_storage.exists(sample_bookmark.id)

        temp_storage.add(sample_bookmark)

        assert temp_storage.exists(sample_bookmark.id)

    def test_count(self, temp_storage, sample_bookmarks):
        """测试计数"""
        assert temp_storage.count() == 0

        for bookmark in sample_bookmarks:
            temp_storage.add(bookmark)

        assert temp_storage.count() == len(sample_bookmarks)

    def test_find_by_url(self, temp_storage, sample_bookmark):
        """测试通过 URL 查找"""
        temp_storage.add(sample_bookmark)

        found = temp_storage.find_by_url(sample_bookmark.url)

        assert found is not None
        assert found.id == sample_bookmark.id

    def test_find_by_url_not_found(self, temp_storage):
        """测试通过 URL 查找（不存在）"""
        found = temp_storage.find_by_url("https://nonexistent.com")

        assert found is None

    def test_get_metadata(self, temp_storage, sample_bookmark):
        """测试获取元数据"""
        temp_storage.add(sample_bookmark)

        metadata = temp_storage.get_metadata()

        assert 'created_at' in metadata
        assert 'updated_at' in metadata
        assert metadata['total_count'] == 1

    def test_persistence(self, temp_data_dir, sample_bookmark):
        """测试数据持久化"""
        data_file = temp_data_dir / 'bookmarks.json'

        # 创建存储并添加数据
        storage1 = JSONStorage(str(data_file))
        storage1.add(sample_bookmark)

        # 创建新的存储实例（模拟程序重启）
        storage2 = JSONStorage(str(data_file))

        # 验证数据仍然存在
        assert storage2.count() == 1
        retrieved = storage2.get(sample_bookmark.id)
        assert retrieved is not None
        assert retrieved.url == sample_bookmark.url
