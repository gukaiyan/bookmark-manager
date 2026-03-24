#!/usr/bin/env python3
"""
书签管理器功能演示脚本
"""

from pathlib import Path
from bookmarks.storage.json_storage import JSONStorage
from bookmarks.core.manager import BookmarkManager


def print_section(title):
    """打印分节标题"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def print_bookmark(bookmark, prefix=""):
    """打印书签信息"""
    print(f"{prefix}[{bookmark.short_id}] {bookmark.title}")
    print(f"{prefix}  URL: {bookmark.url}")
    print(f"{prefix}  标签: {', '.join(bookmark.tags) if bookmark.tags else '(无)'}")
    if bookmark.notes:
        print(f"{prefix}  备注: {bookmark.notes}")


def main():
    print("=" * 70)
    print("  书签管理器 - 核心功能演示")
    print("=" * 70)

    # 初始化
    data_file = Path.home() / '.bookmarks' / 'manager_demo.json'
    storage = JSONStorage(str(data_file))
    manager = BookmarkManager(storage)

    print(f"\n✓ 初始化书签管理器")
    print(f"  数据文件: {data_file}")
    print(f"  当前书签数: {manager.count()}")

    # 1. 添加书签
    print_section("1. 添加书签")

    bookmarks_data = [
        {
            "url": "https://docs.python.org/3/",
            "title": "Python 3 Documentation",
            "tags": ["python", "docs", "programming"],
            "notes": "官方 Python 文档"
        },
        {
            "url": "https://flask.palletsprojects.com/",
            "title": "Flask Web Framework",
            "tags": ["Python", "Web", "Flask"],  # 测试大小写规范化
        },
        {
            "url": "https://github.com/",
            "title": "GitHub",
            "tags": ["tools", "dev", "git"],
        },
        {
            "url": "https://www.python.org/",
            "title": "Python Homepage",
            "tags": ["python"],
        },
    ]

    added_bookmarks = []
    for data in bookmarks_data:
        bookmark = manager.add_bookmark(**data)
        added_bookmarks.append(bookmark)
        print(f"✓ 已添加: {bookmark.title} ({bookmark.short_id})")

    print(f"\n当前书签数: {manager.count()}")

    # 2. 搜索功能
    print_section("2. 搜索功能")

    query = "python"
    print(f"搜索关键词: '{query}'")
    results = manager.search_bookmarks(query)
    print(f"找到 {len(results)} 个结果:\n")

    for i, bookmark in enumerate(results, 1):
        print(f"{i}. ", end="")
        print_bookmark(bookmark)
        print()

    # 3. 标签筛选
    print_section("3. 标签筛选")

    tag = "python"
    print(f"筛选标签: '{tag}'")
    filtered = manager.list_bookmarks(tags=[tag])
    print(f"找到 {len(filtered)} 个书签:\n")

    for bookmark in filtered:
        print(f"  • {bookmark.title}")

    # 4. 获取所有标签
    print_section("4. 所有标签统计")

    all_tags = manager.get_all_tags()
    print(f"共 {len(all_tags)} 个标签:\n")

    for tag, count in sorted(all_tags.items(), key=lambda x: x[1], reverse=True):
        print(f"  {tag:15} ({count})")

    # 5. 更新书签
    print_section("5. 更新书签")

    bookmark_to_update = added_bookmarks[0]
    print(f"更新书签: {bookmark_to_update.title}")
    print("\n修改前:")
    print_bookmark(bookmark_to_update, "  ")

    updated = manager.update_bookmark(
        bookmark_to_update.short_id,
        title="Python 官方文档（已更新）",
        add_tags=["favorite", "reference"]
    )

    print("\n修改后:")
    print_bookmark(updated, "  ")

    # 6. 短 ID 查询
    print_section("6. 短 ID 查询")

    short_id = bookmark_to_update.short_id
    print(f"通过短 ID 查询: {short_id}")

    found = manager.get_bookmark(short_id)
    if found:
        print(f"✓ 找到书签:")
        print_bookmark(found, "  ")

    # 7. 排序
    print_section("7. 排序功能")

    print("按标题排序（升序）:")
    sorted_bookmarks = manager.list_bookmarks(sort_by='title', reverse=False)
    for i, bookmark in enumerate(sorted_bookmarks, 1):
        print(f"  {i}. {bookmark.title}")

    # 8. 统计信息
    print_section("8. 统计信息")

    stats = manager.get_statistics()
    print(f"总书签数:         {stats['total_bookmarks']}")
    print(f"标签总数:         {stats['total_tags']}")
    print(f"平均每书签标签数: {stats['avg_tags_per_bookmark']:.1f}")
    print(f"\n热门标签 Top 5:")
    for tag, count in stats['top_tags']:
        print(f"  {tag:15} ({count})")

    # 9. 删除书签
    print_section("9. 删除书签")

    to_delete = added_bookmarks[-1]
    print(f"删除书签: {to_delete.title} ({to_delete.short_id})")

    deleted = manager.delete_bookmark(to_delete.short_id)
    print(f"✓ 已删除: {deleted.title}")
    print(f"剩余书签数: {manager.count()}")

    # 10. 最终列表
    print_section("10. 最终书签列表")

    all_bookmarks = manager.list_bookmarks()
    print(f"共 {len(all_bookmarks)} 个书签:\n")

    for i, bookmark in enumerate(all_bookmarks, 1):
        print(f"{i}. ", end="")
        print_bookmark(bookmark)
        print()

    print("=" * 70)
    print("  演示完成！")
    print("=" * 70)


if __name__ == '__main__':
    main()
