"""
CLI 主入口
"""

import click
from pathlib import Path

from bookmarks.storage.json_storage import JSONStorage
from bookmarks.core.manager import BookmarkManager
from bookmarks import __version__


# 默认数据文件路径
DEFAULT_DATA_FILE = Path.home() / '.bookmarks' / 'bookmarks.json'


@click.group()
@click.version_option(version=__version__, prog_name='bookmark')
@click.option(
    '--data-file',
    type=click.Path(),
    default=str(DEFAULT_DATA_FILE),
    help='数据文件路径',
    envvar='BOOKMARK_DATA_FILE',
)
@click.pass_context
def cli(ctx, data_file):
    """
    书签管理工具 - 在命令行中管理你的网页书签

    \b
    常用命令:
      bookmark add <URL>           添加书签
      bookmark list                列出所有书签
      bookmark search <关键词>     搜索书签
      bookmark delete <ID>         删除书签

    \b
    查看帮助:
      bookmark --help              查看所有命令
      bookmark <命令> --help       查看特定命令的帮助
    """
    # 初始化存储和管理器
    storage = JSONStorage(data_file)
    manager = BookmarkManager(storage)

    # 将管理器保存到上下文中，供子命令使用
    ctx.ensure_object(dict)
    ctx.obj['manager'] = manager
    ctx.obj['storage'] = storage


# 导入所有子命令
from bookmarks.cli import commands

# 注册子命令
cli.add_command(commands.add)
cli.add_command(commands.list_cmd)
cli.add_command(commands.search)
cli.add_command(commands.delete)
cli.add_command(commands.edit)
cli.add_command(commands.show)
cli.add_command(commands.tags)
cli.add_command(commands.stats)
cli.add_command(commands.export)


if __name__ == '__main__':
    cli()
