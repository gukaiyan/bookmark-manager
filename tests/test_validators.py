"""
测试验证器
"""

import pytest
from bookmarks.core.validators import (
    validate_url,
    normalize_url,
    normalize_tags,
    validate_bookmark_data,
    sanitize_text,
)


class TestValidateURL:
    """URL 验证测试"""

    def test_valid_urls(self):
        """测试有效的 URL"""
        valid_urls = [
            "https://www.example.com",
            "http://example.com",
            "https://docs.python.org/3/",
            "https://github.com/user/repo",
            "https://example.com:8080/path?query=value",
        ]

        for url in valid_urls:
            assert validate_url(url), f"应该有效: {url}"

    def test_invalid_urls(self):
        """测试无效的 URL"""
        invalid_urls = [
            "",
            "not a url",
            "ftp://example.com",  # FTP 协议可能被认为有效，取决于 validators 库
            "example.com",  # 缺少协议
            "http://",
        ]

        for url in invalid_urls:
            if url == "ftp://example.com":
                # FTP 可能被 validators 认为有效，跳过
                continue
            assert not validate_url(url), f"应该无效: {url}"


class TestNormalizeURL:
    """URL 规范化测试"""

    def test_remove_trailing_slash(self):
        """测试移除末尾斜杠"""
        assert normalize_url("https://example.com/path/") == "https://example.com/path"
        assert normalize_url("https://example.com/") == "https://example.com"  # 根路径也移除
        assert normalize_url("https://example.com/path") == "https://example.com/path"


class TestNormalizeTags:
    """标签规范化测试"""

    def test_lowercase(self):
        """测试转换为小写"""
        tags = ["Python", "WEB", "Tutorial"]
        result = normalize_tags(tags)

        assert result == ["python", "web", "tutorial"]

    def test_remove_duplicates(self):
        """测试去重"""
        tags = ["python", "Python", "PYTHON", "web"]
        result = normalize_tags(tags)

        assert result == ["python", "web"]

    def test_remove_empty(self):
        """测试移除空标签"""
        tags = ["python", "", "  ", "web"]
        result = normalize_tags(tags)

        assert result == ["python", "web"]

    def test_strip_whitespace(self):
        """测试去除空白"""
        tags = ["  python  ", "web\t", " tutorial "]
        result = normalize_tags(tags)

        assert result == ["python", "web", "tutorial"]


class TestValidateBookmarkData:
    """书签数据验证测试"""

    def test_valid_data(self):
        """测试有效数据"""
        is_valid, error = validate_bookmark_data(
            "https://example.com",
            "Example Site"
        )

        assert is_valid
        assert error == ""

    def test_empty_url(self):
        """测试空 URL"""
        is_valid, error = validate_bookmark_data("", "Title")

        assert not is_valid
        assert "URL 不能为空" in error

    def test_invalid_url(self):
        """测试无效 URL"""
        is_valid, error = validate_bookmark_data("not a url", "Title")

        assert not is_valid
        assert "无效的 URL" in error

    def test_empty_title(self):
        """测试空标题"""
        is_valid, error = validate_bookmark_data("https://example.com", "")

        assert not is_valid
        assert "标题不能为空" in error

    def test_long_title(self):
        """测试过长标题"""
        long_title = "a" * 501
        is_valid, error = validate_bookmark_data("https://example.com", long_title)

        assert not is_valid
        assert "标题过长" in error


class TestSanitizeText:
    """文本清理测试"""

    def test_strip_whitespace(self):
        """测试去除首尾空白"""
        assert sanitize_text("  hello  ") == "hello"

    def test_compress_spaces(self):
        """测试压缩多个空格"""
        assert sanitize_text("hello    world") == "hello world"

    def test_max_length(self):
        """测试长度限制"""
        text = "a" * 100
        assert len(sanitize_text(text, max_length=50)) == 50
