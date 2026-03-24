"""
JSON 文件存储实现
"""

import json
from pathlib import Path
from typing import List, Optional, Dict, Any

from bookmarks.storage.base import StorageBackend
from bookmarks.models.bookmark import Bookmark
from bookmarks.utils.file_helper import (
    atomic_write,
    create_backup,
    ensure_directory,
    safe_read_json,
)
from bookmarks.utils.datetime_helper import get_current_timestamp


class JSONStorage(StorageBackend):
    """
    JSON 文件存储实现

    数据格式:
    {
        "version": "1.0",
        "metadata": {
            "created_at": "...",
            "updated_at": "...",
            "total_count": 0
        },
        "bookmarks": [...]
    }
    """

    VERSION = "1.0"

    def __init__(self, data_file: str = None):
        """
        初始化 JSON 存储

        Args:
            data_file: 数据文件路径（默认 ~/.bookmarks/bookmarks.json）
        """
        if data_file is None:
            # 默认路径
            data_file = Path.home() / '.bookmarks' / 'bookmarks.json'

        self.data_file = Path(data_file)
        self.backup_dir = self.data_file.parent / 'backups'

        # 确保目录存在
        ensure_directory(self.data_file.parent)
        ensure_directory(self.backup_dir)

        # 初始化数据文件
        self._ensure_data_file()

    def _ensure_data_file(self) -> None:
        """确保数据文件存在，不存在则创建"""
        if not self.data_file.exists():
            initial_data = {
                'version': self.VERSION,
                'metadata': {
                    'created_at': get_current_timestamp(),
                    'updated_at': get_current_timestamp(),
                    'total_count': 0,
                },
                'bookmarks': [],
            }
            self._write_data(initial_data, backup=False)

    def _read_data(self) -> Dict[str, Any]:
        """
        读取数据文件

        Returns:
            dict: 数据字典

        Raises:
            json.JSONDecodeError: JSON 格式错误
        """
        try:
            return safe_read_json(self.data_file)
        except json.JSONDecodeError as e:
            raise ValueError(f"数据文件损坏: {e}")

    def _write_data(self, data: Dict[str, Any], backup: bool = True) -> None:
        """
        写入数据文件

        Args:
            data: 数据字典
            backup: 是否在写入前创建备份
        """
        # 创建备份
        if backup and self.data_file.exists():
            try:
                create_backup(self.data_file, self.backup_dir, keep=10)
            except Exception:
                pass  # 备份失败不影响写入

        # 更新元数据
        data['metadata']['updated_at'] = get_current_timestamp()
        data['metadata']['total_count'] = len(data.get('bookmarks', []))

        # 原子写入
        atomic_write(self.data_file, data)

    def add(self, bookmark: Bookmark) -> None:
        """添加书签"""
        data = self._read_data()
        data['bookmarks'].append(bookmark.to_dict())
        self._write_data(data)

    def get(self, bookmark_id: str) -> Optional[Bookmark]:
        """获取单个书签"""
        data = self._read_data()
        for b_dict in data['bookmarks']:
            if b_dict['id'] == bookmark_id:
                return Bookmark.from_dict(b_dict)
        return None

    def get_all(self) -> List[Bookmark]:
        """获取所有书签"""
        data = self._read_data()
        return [Bookmark.from_dict(b) for b in data['bookmarks']]

    def update(self, bookmark: Bookmark) -> None:
        """
        更新书签

        Raises:
            ValueError: 书签不存在
        """
        data = self._read_data()
        for i, b_dict in enumerate(data['bookmarks']):
            if b_dict['id'] == bookmark.id:
                data['bookmarks'][i] = bookmark.to_dict()
                self._write_data(data)
                return

        raise ValueError(f"书签不存在: {bookmark.id}")

    def delete(self, bookmark_id: str) -> bool:
        """删除书签"""
        data = self._read_data()
        original_count = len(data['bookmarks'])

        data['bookmarks'] = [
            b for b in data['bookmarks'] if b['id'] != bookmark_id
        ]

        if len(data['bookmarks']) < original_count:
            self._write_data(data)
            return True

        return False

    def exists(self, bookmark_id: str) -> bool:
        """检查书签是否存在"""
        return self.get(bookmark_id) is not None

    def count(self) -> int:
        """获取书签总数"""
        data = self._read_data()
        return len(data['bookmarks'])

    def find_by_url(self, url: str) -> Optional[Bookmark]:
        """
        通过 URL 查找书签

        Args:
            url: URL 地址

        Returns:
            Bookmark: 找到的书签，不存在返回 None
        """
        for bookmark in self.get_all():
            if bookmark.url == url:
                return bookmark
        return None

    def get_metadata(self) -> Dict[str, Any]:
        """
        获取元数据

        Returns:
            dict: 元数据字典
        """
        data = self._read_data()
        return data.get('metadata', {})
