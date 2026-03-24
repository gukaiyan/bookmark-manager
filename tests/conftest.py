"""
Pytest 配置和共享 fixtures
"""

import pytest
import tempfile
from pathlib import Path

from bookmarks.models.bookmark import Bookmark
from bookmarks.storage.json_storage import JSONStorage


@pytest.fixture
def temp_data_dir():
    """临时数据目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def temp_storage(temp_data_dir):
    """临时 JSON 存储"""
    data_file = temp_data_dir / 'test_bookmarks.json'
    storage = JSONStorage(str(data_file))
    return storage


@pytest.fixture
def sample_bookmark():
    """示例书签"""
    return Bookmark(
        url="https://docs.python.org",
        title="Python Documentation",
        tags=["python", "docs"],
        notes="Official Python docs"
    )


@pytest.fixture
def sample_bookmarks():
    """多个示例书签"""
    return [
        Bookmark(
            url="https://docs.python.org",
            title="Python Docs",
            tags=["python", "docs"],
        ),
        Bookmark(
            url="https://flask.palletsprojects.com",
            title="Flask Documentation",
            tags=["python", "web", "flask"],
        ),
        Bookmark(
            url="https://github.com",
            title="GitHub",
            tags=["tools", "dev"],
        ),
    ]
