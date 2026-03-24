"""
CLI 子命令实现
"""

import click
import sys

from bookmarks.cli.formatters import (
    success, error, warning, info,
    format_bookmark_table, format_bookmark_detail,
    format_bookmark_added, format_bookmark_updated, format_bookmark_deleted,
    format_tags_list, format_statistics,
    format_search_results, format_list_header,
    confirm_delete,
)


@click.command('add')
@click.argument('url')
@click.option('-t', '--title', help='书签标题（默认使用 URL）')
@click.option('-T', '--tags', help='标签（逗号分隔，如: python,web）')
@click.option('-n', '--notes', help='备注信息')
@click.option('-f', '--force', is_flag=True, help='强制添加（即使 URL 已存在）')
@click.pass_context
def add(ctx, url, title, tags, notes, force):
    """添加新书签

    \b
    示例:
      bookmark add https://docs.python.org
      bookmark add https://docs.python.org -t "Python Docs" -T python,docs
      bookmark add https://example.com -n "需要稍后阅读" -f
    """
    manager = ctx.obj['manager']

    # 解析标签
    tag_list = [t.strip() for t in tags.split(',')] if tags else []

    try:
        bookmark = manager.add_bookmark(
            url=url,
            title=title,
            tags=tag_list,
            notes=notes or "",
            force=force
        )

        click.echo(format_bookmark_added(bookmark))

    except ValueError as e:
        click.echo(error(str(e)), err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(error(f"添加失败: {e}"), err=True)
        sys.exit(1)


@click.command('list')
@click.option('-T', '--tag', multiple=True, help='按标签筛选（可多次使用）')
@click.option('-s', '--sort', 'sort_by',
              type=click.Choice(['time', 'title', 'url']),
              default='time',
              help='排序方式')
@click.option('-r', '--reverse', is_flag=True, help='倒序排列（默认按时间倒序）')
@click.option('-l', '--limit', type=int, help='限制显示数量')
@click.option('-o', '--offset', type=int, default=0, help='跳过前 N 条')
@click.pass_context
def list_cmd(ctx, tag, sort_by, reverse, limit, offset):
    """列出所有书签或按条件筛选

    \b
    示例:
      bookmark list                          # 列出所有书签
      bookmark list -T python                # 筛选标签
      bookmark list --sort title             # 按标题排序
      bookmark list -l 10                    # 只显示 10 条
    """
    manager = ctx.obj['manager']

    # 排序字段映射
    sort_map = {
        'time': 'created_at',
        'title': 'title',
        'url': 'url'
    }

    # 如果是按时间排序且没有指定 reverse，默认倒序
    if sort_by == 'time' and not reverse:
        reverse = True

    try:
        bookmarks = manager.list_bookmarks(
            tags=list(tag) if tag else None,
            sort_by=sort_map[sort_by],
            reverse=reverse,
            limit=limit,
            offset=offset
        )

        if not bookmarks:
            click.echo(warning("没有找到书签"))
            return

        # 显示头部信息
        filters = {
            'tags': list(tag) if tag else None,
            'sort_by': sort_map[sort_by],
            'reverse': reverse
        }
        click.echo(format_list_header(len(bookmarks), filters))
        click.echo()

        # 显示表格
        click.echo(format_bookmark_table(bookmarks))

    except Exception as e:
        click.echo(error(f"列出失败: {e}"), err=True)
        sys.exit(1)


@click.command('search')
@click.argument('query')
@click.option('--in', 'search_in',
              type=click.Choice(['title', 'url', 'tags', 'notes', 'all']),
              default='all',
              help='搜索范围')
@click.pass_context
def search(ctx, query, search_in):
    """搜索书签（支持模糊匹配）

    \b
    示例:
      bookmark search python                 # 全文搜索
      bookmark search "machine learning"     # 搜索短语
      bookmark search tutorial --in title    # 只在标题中搜索
    """
    manager = ctx.obj['manager']

    # 确定搜索范围
    if search_in == 'all':
        search_fields = None  # 搜索所有字段
    else:
        search_fields = [search_in]

    try:
        results = manager.search_bookmarks(query, search_in=search_fields)

        click.echo(format_search_results(results, query))

    except Exception as e:
        click.echo(error(f"搜索失败: {e}"), err=True)
        sys.exit(1)


@click.command('delete')
@click.argument('bookmark_id')
@click.option('-f', '--force', is_flag=True, help='跳过确认提示')
@click.pass_context
def delete(ctx, bookmark_id, force):
    """删除书签

    \b
    示例:
      bookmark delete 3f7e9c2a               # 使用短 ID 删除
      bookmark delete 3f7e9c2a --force       # 跳过确认
    """
    manager = ctx.obj['manager']

    try:
        # 获取书签
        bookmark = manager.get_bookmark(bookmark_id)
        if not bookmark:
            click.echo(error(f"未找到 ID 为 '{bookmark_id}' 的书签"), err=True)
            sys.exit(1)

        # 确认删除（除非使用 --force）
        if not force:
            click.echo(confirm_delete(bookmark))
            if not click.confirm("确认删除?", default=False):
                click.echo(info("已取消删除"))
                return

        # 执行删除
        deleted = manager.delete_bookmark(bookmark_id)
        click.echo(format_bookmark_deleted(deleted))

    except ValueError as e:
        click.echo(error(str(e)), err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(error(f"删除失败: {e}"), err=True)
        sys.exit(1)


@click.command('edit')
@click.argument('bookmark_id')
@click.option('-t', '--title', help='修改标题')
@click.option('-u', '--url', help='修改 URL')
@click.option('-T', '--tags', help='覆盖标签（逗号分隔）')
@click.option('--add-tags', help='添加标签（逗号分隔）')
@click.option('--remove-tags', help='移除标签（逗号分隔）')
@click.option('-n', '--notes', help='修改备注')
@click.pass_context
def edit(ctx, bookmark_id, title, url, tags, add_tags, remove_tags, notes):
    """编辑现有书签

    \b
    示例:
      bookmark edit 3f7e9c2a -t "New Title"
      bookmark edit 3f7e9c2a --add-tags favorite
      bookmark edit 3f7e9c2a --remove-tags old-tag
      bookmark edit 3f7e9c2a -T python,docs,new-tag
    """
    manager = ctx.obj['manager']

    # 检查是否有修改
    if not any([title, url, tags, add_tags, remove_tags, notes]):
        click.echo(warning("未指定任何修改内容"), err=True)
        click.echo(info("使用 'bookmark edit --help' 查看帮助"))
        sys.exit(1)

    # 解析标签
    tag_list = [t.strip() for t in tags.split(',')] if tags else None
    add_tag_list = [t.strip() for t in add_tags.split(',')] if add_tags else None
    remove_tag_list = [t.strip() for t in remove_tags.split(',')] if remove_tags else None

    try:
        bookmark = manager.update_bookmark(
            bookmark_id=bookmark_id,
            title=title,
            url=url,
            tags=tag_list,
            add_tags=add_tag_list,
            remove_tags=remove_tag_list,
            notes=notes
        )

        click.echo(format_bookmark_updated(bookmark))

    except ValueError as e:
        click.echo(error(str(e)), err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(error(f"更新失败: {e}"), err=True)
        sys.exit(1)


@click.command('show')
@click.argument('bookmark_id')
@click.pass_context
def show(ctx, bookmark_id):
    """显示书签详细信息

    \b
    示例:
      bookmark show 3f7e9c2a
    """
    manager = ctx.obj['manager']

    try:
        bookmark = manager.get_bookmark(bookmark_id)
        if not bookmark:
            click.echo(error(f"未找到 ID 为 '{bookmark_id}' 的书签"), err=True)
            sys.exit(1)

        click.echo(format_bookmark_detail(bookmark))

    except ValueError as e:
        click.echo(error(str(e)), err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(error(f"查询失败: {e}"), err=True)
        sys.exit(1)


@click.command('tags')
@click.option('-s', '--sort', 'sort_by',
              type=click.Choice(['count', 'name']),
              default='count',
              help='排序方式')
@click.option('--min-count', type=int, help='只显示使用次数 >= N 的标签')
@click.pass_context
def tags(ctx, sort_by, min_count):
    """列出所有标签及使用次数

    \b
    示例:
      bookmark tags                          # 列出所有标签
      bookmark tags --sort name              # 按名称排序
      bookmark tags --min-count 5            # 只显示使用 >= 5 次的
    """
    manager = ctx.obj['manager']

    try:
        all_tags = manager.get_all_tags()

        if not all_tags:
            click.echo(warning("没有标签"))
            return

        # 过滤
        if min_count:
            all_tags = {tag: count for tag, count in all_tags.items() if count >= min_count}

        if not all_tags:
            click.echo(warning(f"没有使用次数 >= {min_count} 的标签"))
            return

        click.echo(info(f"共 {len(all_tags)} 个标签"))
        click.echo()
        click.echo(format_tags_list(all_tags, sort_by))

    except Exception as e:
        click.echo(error(f"获取标签失败: {e}"), err=True)
        sys.exit(1)


@click.command('stats')
@click.pass_context
def stats(ctx):
    """显示书签统计信息

    \b
    示例:
      bookmark stats
    """
    manager = ctx.obj['manager']

    try:
        statistics = manager.get_statistics()
        click.echo(format_statistics(statistics))

    except Exception as e:
        click.echo(error(f"获取统计信息失败: {e}"), err=True)
        sys.exit(1)


@click.command('export')
@click.option('-o', '--output', default='bookmarks.md', help='输出文件路径')
@click.option('-g', '--group-by',
              type=click.Choice(['tag', 'none']),
              default='tag',
              help='分组方式')
@click.pass_context
def export(ctx, output, group_by):
    """导出书签为 Markdown 文件

    \b
    示例:
      bookmark export                        # 导出到 bookmarks.md
      bookmark export -o my_bookmarks.md     # 指定文件名
      bookmark export --group-by none        # 不分组
    """
    manager = ctx.obj['manager']

    try:
        from bookmarks.exporters.markdown import export_to_markdown

        bookmarks = manager.list_bookmarks()

        if not bookmarks:
            click.echo(warning("没有书签可导出"))
            return

        # 导出
        export_to_markdown(bookmarks, output, group_by=group_by == 'tag')

        click.echo(success(f"已导出 {len(bookmarks)} 个书签到: {output}"))

    except Exception as e:
        click.echo(error(f"导出失败: {e}"), err=True)
        sys.exit(1)
