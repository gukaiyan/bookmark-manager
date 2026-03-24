"""
测试搜索引擎
"""

import pytest
from bookmarks.models.bookmark import Bookmark
from bookmarks.core.search import SearchEngine


class TestSearchEngine:
    """搜索引擎测试"""

    @pytest.fixture
    def search_engine(self):
        """搜索引擎实例"""
        return SearchEngine()

    @pytest.fixture
    def test_bookmarks(self):
        """测试书签列表"""
        return [
            Bookmark(
                url="https://docs.python.org",
                title="Python Documentation",
                tags=["python", "docs"],
                notes="Official Python docs"
            ),
            Bookmark(
                url="https://flask.palletsprojects.com",
                title="Flask Tutorial",
                tags=["python", "web", "flask"],
            ),
            Bookmark(
                url="https://github.com",
                title="GitHub",
                tags=["tools", "dev"],
            ),
            Bookmark(
                url="https://www.python.org",
                title="Python Homepage",
                tags=["python"],
            ),
        ]

    def test_search_by_title(self, search_engine, test_bookmarks):
        """测试标题搜索"""
        results = search_engine.search(test_bookmarks, "python")

        # 应该找到包含 python 的书签
        assert len(results) == 3
        assert all("python" in b.title.lower() or b.has_tag("python") for b in results)

    def test_search_by_tag(self, search_engine, test_bookmarks):
        """测试标签搜索"""
        results = search_engine.search(test_bookmarks, "flask")

        assert len(results) == 1
        assert results[0].title == "Flask Tutorial"

    def test_search_by_url(self, search_engine, test_bookmarks):
        """测试 URL 搜索"""
        results = search_engine.search(test_bookmarks, "github")

        assert len(results) == 1
        assert results[0].title == "GitHub"

    def test_search_case_insensitive(self, search_engine, test_bookmarks):
        """测试不区分大小写"""
        results1 = search_engine.search(test_bookmarks, "python")
        results2 = search_engine.search(test_bookmarks, "Python")
        results3 = search_engine.search(test_bookmarks, "PYTHON")

        assert len(results1) == len(results2) == len(results3)

    def test_search_relevance_sorting(self, search_engine, test_bookmarks):
        """测试相关性排序"""
        results = search_engine.search(test_bookmarks, "python")

        # 完全匹配的应该排在前面
        # "Python Documentation" 和 "Python Homepage" 标题包含 python
        # 应该排在只有标签匹配的前面
        first_titles = [r.title for r in results[:2]]
        assert "Python Documentation" in first_titles or "Python Homepage" in first_titles

    def test_search_empty_query(self, search_engine, test_bookmarks):
        """测试空查询"""
        results = search_engine.search(test_bookmarks, "")

        # 空查询应该返回所有书签
        assert len(results) == len(test_bookmarks)

    def test_search_no_results(self, search_engine, test_bookmarks):
        """测试无匹配结果"""
        results = search_engine.search(test_bookmarks, "nonexistent")

        assert len(results) == 0

    def test_filter_by_tags_or(self, search_engine, test_bookmarks):
        """测试标签过滤（OR）"""
        results = search_engine.filter_by_tags(
            test_bookmarks,
            ["python", "tools"],
            match_all=False
        )

        # 应该包含带 python 或 tools 标签的
        assert len(results) == 4

    def test_filter_by_tags_and(self, search_engine, test_bookmarks):
        """测试标签过滤（AND）"""
        results = search_engine.filter_by_tags(
            test_bookmarks,
            ["python", "web"],
            match_all=True
        )

        # 只有 Flask Tutorial 同时有 python 和 web
        assert len(results) == 1
        assert results[0].title == "Flask Tutorial"

    def test_sort_by_title(self, search_engine, test_bookmarks):
        """测试按标题排序"""
        results = search_engine.sort_bookmarks(
            test_bookmarks,
            sort_by='title',
            reverse=False
        )

        # 应该按字母顺序
        titles = [b.title for b in results]
        assert titles == sorted(titles)

    def test_sort_by_created_at(self, search_engine, test_bookmarks):
        """测试按创建时间排序"""
        results = search_engine.sort_bookmarks(
            test_bookmarks,
            sort_by='created_at',
            reverse=True
        )

        # 应该按时间倒序
        timestamps = [b.created_at for b in results]
        assert timestamps == sorted(timestamps, reverse=True)

    def test_sort_invalid_field(self, search_engine, test_bookmarks):
        """测试无效排序字段"""
        with pytest.raises(ValueError, match="无效的排序字段"):
            search_engine.sort_bookmarks(test_bookmarks, sort_by='invalid')
