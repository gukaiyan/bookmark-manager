"""
CLI 输出格式化工具
"""

from typing import List, Dict, Any
from tabulate import tabulate
import colorama
from colorama import Fore, Style

from bookmarks.models.bookmark import Bookmark
from bookmarks.utils.datetime_helper import format_date_only, format_timestamp

# 初始化 colorama
colorama.init(autoreset=True)


def success(message: str) -> str:
    """成功消息（绿色）"""
    return f"{Fore.GREEN}✓{Style.RESET_ALL} {message}"


def error(message: str) -> str:
    """错误消息（红色）"""
    return f"{Fore.RED}✗{Style.RESET_ALL} {message}"


def warning(message: str) -> str:
    """警告消息（黄色）"""
    return f"{Fore.YELLOW}⚠{Style.RESET_ALL} {message}"


def info(message: str) -> str:
    """信息消息（蓝色）"""
    return f"{Fore.CYAN}ℹ{Style.RESET_ALL} {message}"


def bold(text: str) -> str:
    """粗体文本"""
    return f"{Style.BRIGHT}{text}{Style.RESET_ALL}"


def dim(text: str) -> str:
    """灰色文本"""
    return f"{Style.DIM}{text}{Style.RESET_ALL}"


def truncate(text: str, max_length: int = 50) -> str:
    """截断过长文本"""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def format_bookmark_table(bookmarks: List[Bookmark], show_notes: bool = False) -> str:
    """
    格式化书签为表格

    Args:
        bookmarks: 书签列表
        show_notes: 是否显示备注列

    Returns:
        str: 表格字符串
    """
    if not bookmarks:
        return dim("(无书签)")

    headers = ["ID", "标题", "URL", "标签"]
    if show_notes:
        headers.append("备注")

    rows = []
    for bookmark in bookmarks:
        row = [
            dim(bookmark.short_id),
            truncate(bookmark.title, 30),
            dim(truncate(bookmark.url, 40)),
            ", ".join(bookmark.tags[:3]) if bookmark.tags else dim("(无)"),
        ]
        if show_notes:
            row.append(truncate(bookmark.notes, 20) if bookmark.notes else dim("(无)"))
        rows.append(row)

    return tabulate(rows, headers=headers, tablefmt="simple")


def format_bookmark_detail(bookmark: Bookmark) -> str:
    """
    格式化书签详情

    Args:
        bookmark: 书签对象

    Returns:
        str: 详情字符串
    """
    lines = [
        "─" * 70,
        bold("书签详情"),
        "─" * 70,
        "",
        f"{bold('ID:')}          {bookmark.id}",
        f"{bold('短 ID:')}       {bookmark.short_id}",
        f"{bold('标题:')}        {bookmark.title}",
        f"{bold('URL:')}         {bookmark.url}",
        f"{bold('标签:')}        {', '.join(bookmark.tags) if bookmark.tags else dim('(无)')}",
        f"{bold('备注:')}        {bookmark.notes if bookmark.notes else dim('(无)')}",
        "",
        f"{bold('创建时间:')}    {format_timestamp(bookmark.created_at)}",
        f"{bold('更新时间:')}    {format_timestamp(bookmark.updated_at)}",
        "",
        "─" * 70,
    ]
    return "\n".join(lines)


def format_bookmark_added(bookmark: Bookmark) -> str:
    """
    格式化书签添加成功消息

    Args:
        bookmark: 书签对象

    Returns:
        str: 成功消息
    """
    lines = [
        success("书签已添加"),
        f"  ID:     {dim(bookmark.short_id)}",
        f"  标题:   {bookmark.title}",
        f"  URL:    {dim(bookmark.url)}",
    ]
    if bookmark.tags:
        lines.append(f"  标签:   {', '.join(bookmark.tags)}")
    return "\n".join(lines)


def format_bookmark_updated(bookmark: Bookmark) -> str:
    """格式化书签更新成功消息"""
    return success(f"书签已更新: {bookmark.title} ({bookmark.short_id})")


def format_bookmark_deleted(bookmark: Bookmark) -> str:
    """格式化书签删除成功消息"""
    return success(f"书签已删除: {bookmark.title} ({bookmark.short_id})")


def format_tags_list(tags_dict: Dict[str, int], sort_by: str = 'count') -> str:
    """
    格式化标签列表

    Args:
        tags_dict: {tag: count} 字典
        sort_by: 排序方式 ('count' 或 'name')

    Returns:
        str: 标签列表字符串
    """
    if not tags_dict:
        return dim("(无标签)")

    # 排序
    if sort_by == 'count':
        sorted_tags = sorted(tags_dict.items(), key=lambda x: x[1], reverse=True)
    else:
        sorted_tags = sorted(tags_dict.items(), key=lambda x: x[0])

    # 构建表格
    headers = ["标签", "使用次数"]
    rows = [[tag, count] for tag, count in sorted_tags]

    return tabulate(rows, headers=headers, tablefmt="simple")


def format_statistics(stats: Dict[str, Any]) -> str:
    """
    格式化统计信息

    Args:
        stats: 统计数据字典

    Returns:
        str: 统计信息字符串
    """
    lines = [
        "─" * 70,
        bold("书签统计"),
        "─" * 70,
        "",
        f"{bold('总书签数:')}        {stats['total_bookmarks']}",
        f"{bold('标签总数:')}        {stats['total_tags']}",
        f"{bold('平均每书签标签数:')} {stats['avg_tags_per_bookmark']:.1f}",
    ]

    if stats['earliest_bookmark']:
        lines.extend([
            "",
            f"{bold('最早书签:')}        {format_date_only(stats['earliest_bookmark'].created_at)}",
            f"{bold('最新书签:')}        {format_date_only(stats['latest_bookmark'].created_at)}",
        ])

    if stats['top_tags']:
        lines.extend([
            "",
            bold("热门标签 Top 5:"),
        ])
        for tag, count in stats['top_tags']:
            lines.append(f"  {tag:20} ({count})")

    lines.extend(["", "─" * 70])

    return "\n".join(lines)


def format_search_results(bookmarks: List[Bookmark], query: str) -> str:
    """
    格式化搜索结果

    Args:
        bookmarks: 搜索结果列表
        query: 搜索关键词

    Returns:
        str: 搜索结果字符串
    """
    if not bookmarks:
        return warning(f"未找到包含 '{query}' 的书签")

    header = info(f"找到 {len(bookmarks)} 个匹配的书签（关键词: '{query}'）\n")
    table = format_bookmark_table(bookmarks)

    return header + "\n" + table


def format_list_header(total: int, filters: Dict[str, Any] = None) -> str:
    """
    格式化列表头部信息

    Args:
        total: 总数
        filters: 过滤条件

    Returns:
        str: 头部信息
    """
    parts = [f"共 {bold(str(total))} 个书签"]

    if filters:
        if filters.get('tags'):
            parts.append(f"（标签: {', '.join(filters['tags'])}）")
        if filters.get('sort_by'):
            sort_name = {
                'created_at': '创建时间',
                'updated_at': '更新时间',
                'title': '标题',
                'url': 'URL'
            }.get(filters['sort_by'], filters['sort_by'])
            order = '倒序' if filters.get('reverse') else '顺序'
            parts.append(f"（排序: {sort_name} {order}）")

    return info(" ".join(parts))


def confirm_delete(bookmark: Bookmark) -> str:
    """
    格式化删除确认消息

    Args:
        bookmark: 要删除的书签

    Returns:
        str: 确认消息
    """
    lines = [
        warning("即将删除以下书签:"),
        "",
        f"  ID:     {dim(bookmark.short_id)}",
        f"  标题:   {bookmark.title}",
        f"  URL:    {dim(bookmark.url)}",
    ]
    if bookmark.tags:
        lines.append(f"  标签:   {', '.join(bookmark.tags)}")

    lines.extend(["", ""])

    return "\n".join(lines)
