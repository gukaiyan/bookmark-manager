#!/usr/bin/env python3
"""
存储层功能演示脚本
"""

from pathlib import Path
from bookmarks.models.bookmark import Bookmark
from bookmarks.storage.json_storage import JSONStorage


def main():
    print("=" * 60)
    print("书签管理系统 - 存储层演示")
    print("=" * 60)

    # 使用临时数据文件
    data_file = Path.home() / '.bookmarks' / 'demo_bookmarks.json'
    storage = JSONStorage(str(data_file))

    print(f"\n✓ 初始化存储: {data_file}")
    print(f"  当前书签数: {storage.count()}")

    # 创建示例书签
    print("\n📌 创建示例书签...")

    bookmarks = [
        Bookmark(
            url="https://docs.python.org/3/",
            title="Python 3 Documentation",
            tags=["python", "docs", "programming"],
            notes="官方 Python 文档"
        ),
        Bookmark(
            url="https://flask.palletsprojects.com/",
            title="Flask Web Framework",
            tags=["python", "web", "flask"],
            notes="轻量级 Web 框架"
        ),
        Bookmark(
            url="https://github.com/",
            title="GitHub",
            tags=["tools", "dev", "git"],
            notes="代码托管平台"
        ),
    ]

    # 添加书签
    print("\n➕ 添加书签到存储...")
    for bookmark in bookmarks:
        storage.add(bookmark)
        print(f"  ✓ {bookmark.title} ({bookmark.short_id})")

    print(f"\n当前书签数: {storage.count()}")

    # 获取所有书签
    print("\n📋 列出所有书签:")
    all_bookmarks = storage.get_all()
    for i, b in enumerate(all_bookmarks, 1):
        print(f"  {i}. [{b.short_id}] {b.title}")
        print(f"     URL: {b.url}")
        print(f"     标签: {', '.join(b.tags)}")
        print()

    # 查询功能演示
    print("🔍 查询功能演示:")
    test_bookmark = all_bookmarks[0]
    print(f"  通过 ID 查找: {test_bookmark.short_id}")

    found = storage.get(test_bookmark.id)
    if found:
        print(f"  ✓ 找到: {found.title}")

    # URL 查找
    print(f"\n  通过 URL 查找: {test_bookmark.url}")
    found_by_url = storage.find_by_url(test_bookmark.url)
    if found_by_url:
        print(f"  ✓ 找到: {found_by_url.title}")

    # 更新书签
    print("\n✏️  更新书签:")
    test_bookmark.title = "Python 官方文档（已更新）"
    test_bookmark.add_tags("favorite")
    storage.update(test_bookmark)
    print(f"  ✓ 已更新: {test_bookmark.title}")
    print(f"  ✓ 新标签: {', '.join(test_bookmark.tags)}")

    # 删除书签
    print("\n🗑️  删除书签:")
    to_delete = all_bookmarks[-1]
    print(f"  删除: {to_delete.title} ({to_delete.short_id})")
    storage.delete(to_delete.id)
    print(f"  ✓ 已删除")
    print(f"  剩余书签数: {storage.count()}")

    # 元数据
    print("\n📊 存储元数据:")
    metadata = storage.get_metadata()
    print(f"  总数: {metadata['total_count']}")
    print(f"  创建时间: {metadata['created_at']}")
    print(f"  更新时间: {metadata['updated_at']}")

    # 数据文件位置
    print(f"\n💾 数据文件位置:")
    print(f"  主文件: {data_file}")
    print(f"  备份目录: {data_file.parent / 'backups'}")

    backup_count = len(list((data_file.parent / 'backups').glob('*.bak.*')))
    print(f"  备份文件数: {backup_count}")

    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
