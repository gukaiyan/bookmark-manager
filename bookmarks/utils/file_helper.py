"""
文件操作工具
"""

import json
import os
import shutil
from pathlib import Path
from typing import Any, Dict
from datetime import datetime


def atomic_write(filepath: Path, data: Dict[str, Any]) -> None:
    """
    原子写入 JSON 文件，防止写入中途失败导致数据损坏

    工作原理:
    1. 先写入临时文件
    2. 写入成功后，原子性地重命名为目标文件
    3. os.replace() 在所有平台上都是原子操作

    Args:
        filepath: 目标文件路径
        data: 要写入的数据（字典）
    """
    filepath = Path(filepath)
    temp_file = filepath.parent / (filepath.name + '.tmp')

    try:
        # 写入临时文件
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        # 原子重命名（操作系统保证原子性）
        os.replace(temp_file, filepath)

    except Exception as e:
        # 清理临时文件
        if temp_file.exists():
            temp_file.unlink()
        raise IOError(f"原子写入失败: {e}")


def create_backup(filepath: Path, backup_dir: Path = None, keep: int = 10) -> Path:
    """
    创建文件备份

    Args:
        filepath: 源文件路径
        backup_dir: 备份目录（默认为源文件目录下的 backups）
        keep: 保留的最大备份数量

    Returns:
        Path: 备份文件路径
    """
    filepath = Path(filepath)

    if not filepath.exists():
        raise FileNotFoundError(f"源文件不存在: {filepath}")

    # 确定备份目录
    if backup_dir is None:
        backup_dir = filepath.parent / 'backups'

    backup_dir = Path(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)

    # 生成备份文件名（带时间戳）
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_filename = f"{filepath.name}.bak.{timestamp}"
    backup_path = backup_dir / backup_filename

    # 复制文件
    shutil.copy2(filepath, backup_path)

    # 清理旧备份
    cleanup_old_backups(backup_dir, pattern=f"{filepath.name}.bak.*", keep=keep)

    return backup_path


def cleanup_old_backups(backup_dir: Path, pattern: str, keep: int = 10) -> None:
    """
    清理旧备份文件，只保留最新的 N 个

    Args:
        backup_dir: 备份目录
        pattern: 文件名模式（支持通配符）
        keep: 保留数量
    """
    backup_dir = Path(backup_dir)

    if not backup_dir.exists():
        return

    # 查找匹配的备份文件
    backup_files = list(backup_dir.glob(pattern))

    # 按修改时间排序（最新的在前）
    backup_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)

    # 删除超出保留数量的文件
    for old_backup in backup_files[keep:]:
        try:
            old_backup.unlink()
        except OSError:
            pass  # 忽略删除失败


def ensure_directory(dirpath: Path) -> None:
    """
    确保目录存在，不存在则创建

    Args:
        dirpath: 目录路径
    """
    Path(dirpath).mkdir(parents=True, exist_ok=True)


def safe_read_json(filepath: Path) -> Dict[str, Any]:
    """
    安全读取 JSON 文件

    Args:
        filepath: JSON 文件路径

    Returns:
        dict: JSON 数据

    Raises:
        FileNotFoundError: 文件不存在
        json.JSONDecodeError: JSON 格式错误
    """
    filepath = Path(filepath)

    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)
