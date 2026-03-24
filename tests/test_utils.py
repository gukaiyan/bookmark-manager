"""
测试工具函数
"""

import pytest
from pathlib import Path
import json
import time

from bookmarks.utils.id_generator import generate_id, get_short_id, is_valid_uuid
from bookmarks.utils.datetime_helper import (
    get_current_timestamp,
    parse_timestamp,
    format_timestamp,
    format_date_only,
)
from bookmarks.utils.file_helper import atomic_write, create_backup, ensure_directory


class TestIDGenerator:
    """ID 生成器测试"""

    def test_generate_id(self):
        """测试生成 ID"""
        id1 = generate_id()
        id2 = generate_id()

        # 应该是有效的 UUID
        assert is_valid_uuid(id1)
        assert is_valid_uuid(id2)

        # 每次生成的 ID 应该不同
        assert id1 != id2

    def test_get_short_id(self):
        """测试获取短 ID"""
        full_id = "12345678-1234-5678-abcd-1234567890ab"
        short_id = get_short_id(full_id)

        assert short_id == "12345678"
        assert len(short_id) == 8

    def test_is_valid_uuid(self):
        """测试 UUID 验证"""
        valid_uuid = "12345678-1234-5678-abcd-1234567890ab"
        invalid_uuid = "not-a-uuid"

        assert is_valid_uuid(valid_uuid)
        assert not is_valid_uuid(invalid_uuid)


class TestDateTimeHelper:
    """日期时间工具测试"""

    def test_get_current_timestamp(self):
        """测试获取当前时间戳"""
        timestamp = get_current_timestamp()

        assert isinstance(timestamp, str)
        assert timestamp.endswith('Z')
        assert 'T' in timestamp

    def test_parse_timestamp(self):
        """测试解析时间戳"""
        timestamp = "2026-03-24T10:30:00Z"
        dt = parse_timestamp(timestamp)

        assert dt is not None
        assert dt.year == 2026
        assert dt.month == 3
        assert dt.day == 24

    def test_format_timestamp(self):
        """测试格式化时间戳"""
        timestamp = "2026-03-24T10:30:45Z"
        formatted = format_timestamp(timestamp)

        assert "2026-03-24" in formatted
        assert "10:30:45" in formatted

    def test_format_date_only(self):
        """测试只格式化日期"""
        timestamp = "2026-03-24T10:30:45Z"
        date_str = format_date_only(timestamp)

        assert date_str == "2026-03-24"


class TestFileHelper:
    """文件工具测试"""

    def test_atomic_write(self, tmp_path):
        """测试原子写入"""
        test_file = tmp_path / "test.json"
        test_data = {"key": "value", "number": 123}

        atomic_write(test_file, test_data)

        # 验证文件存在且内容正确
        assert test_file.exists()
        with open(test_file, 'r') as f:
            loaded_data = json.load(f)
        assert loaded_data == test_data

    def test_ensure_directory(self, tmp_path):
        """测试确保目录存在"""
        test_dir = tmp_path / "sub" / "dir"

        assert not test_dir.exists()

        ensure_directory(test_dir)

        assert test_dir.exists()
        assert test_dir.is_dir()

    def test_create_backup(self, tmp_path):
        """测试创建备份"""
        # 创建源文件
        source_file = tmp_path / "source.txt"
        source_file.write_text("test content")

        # 创建备份
        backup_path = create_backup(source_file)

        # 验证备份文件存在
        assert backup_path.exists()
        assert backup_path.read_text() == "test content"
        assert "source.txt.bak." in backup_path.name
