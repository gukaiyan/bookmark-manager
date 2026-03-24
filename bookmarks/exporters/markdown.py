"""
Markdown 导出器
"""

from typing import List, Dict
from datetime import datetime
from collections import defaultdict

from bookmarks.models.bookmark import Bookmark
from bookmarks.utils.datetime_helper import format_date_only


def export_to_markdown(
    bookmarks: List[Bookmark],
    output_file: str,
    group_by: bool = True
) -> None:
    """
    导出书签为 Markdown 文件

    Args:
        bookmarks: 书签列表
        output_file: 输出文件路径
        group_by: 是否按标签分组
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        # 写入头部
        f.write("# 我的书签\n\n")
        f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"总计: {len(bookmarks)} 个书签\n\n")
        f.write("---\n\n")

        if group_by:
            # 按标签分组
            _export_by_tags(bookmarks, f)
        else:
            # 不分组，按时间排序
            _export_by_time(bookmarks, f)


def _export_by_tags(bookmarks: List[Bookmark], file) -> None:
    """按标签分组导出"""
    # 按标签分组
    tag_groups = defaultdict(list)
    no_tag_bookmarks = []

    for bookmark in bookmarks:
        if not bookmark.tags:
            no_tag_bookmarks.append(bookmark)
        else:
            for tag in bookmark.tags:
                tag_groups[tag].append(bookmark)

    # 按标签名排序
    sorted_tags = sorted(tag_groups.keys())

    # 导出每个标签组
    for tag in sorted_tags:
        file.write(f"## {tag.capitalize()}\n\n")

        # 按标题排序
        tag_bookmarks = sorted(tag_groups[tag], key=lambda b: b.title.lower())

        for bookmark in tag_bookmarks:
            _write_bookmark(bookmark, file)

        file.write("\n")

    # 导出无标签的书签
    if no_tag_bookmarks:
        file.write("## 未分类\n\n")
        for bookmark in sorted(no_tag_bookmarks, key=lambda b: b.title.lower()):
            _write_bookmark(bookmark, file)


def _export_by_time(bookmarks: List[Bookmark], file) -> None:
    """按时间顺序导出（不分组）"""
    # 按创建时间倒序
    sorted_bookmarks = sorted(bookmarks, key=lambda b: b.created_at, reverse=True)

    for bookmark in sorted_bookmarks:
        _write_bookmark(bookmark, file)


def _write_bookmark(bookmark: Bookmark, file) -> None:
    """写入单个书签"""
    # 标题和链接
    file.write(f"- [{bookmark.title}]({bookmark.url})\n")

    # 标签
    if bookmark.tags:
        tags_str = ", ".join(f"`{tag}`" for tag in bookmark.tags)
        file.write(f"  - 标签: {tags_str}\n")

    # 备注
    if bookmark.notes:
        file.write(f"  - 备注: {bookmark.notes}\n")

    # 时间信息
    file.write(f"  - 添加时间: {format_date_only(bookmark.created_at)}\n")

    file.write("\n")
