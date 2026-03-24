"""
CLI 集成测试
"""

import pytest
import json
from pathlib import Path
from click.testing import CliRunner

from bookmarks.cli.main import cli


class TestCLI:
    """CLI 集成测试"""

    @pytest.fixture
    def runner(self):
        """CLI 测试运行器"""
        return CliRunner()

    @pytest.fixture
    def temp_data_file(self, tmp_path):
        """临时数据文件"""
        data_file = tmp_path / "test_bookmarks.json"
        return str(data_file)

    def test_cli_help(self, runner):
        """测试帮助信息"""
        result = runner.invoke(cli, ['--help'])
        assert result.exit_code == 0
        assert '书签管理工具' in result.output
        assert 'add' in result.output
        assert 'list' in result.output

    def test_cli_version(self, runner):
        """测试版本信息"""
        result = runner.invoke(cli, ['--version'])
        assert result.exit_code == 0
        assert 'version' in result.output.lower()

    def test_add_bookmark_basic(self, runner, temp_data_file):
        """测试添加书签（基本）"""
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add',
            'https://example.com'
        ])

        assert result.exit_code == 0
        assert '书签已添加' in result.output
        assert 'example.com' in result.output

    def test_add_bookmark_with_options(self, runner, temp_data_file):
        """测试添加书签（带选项）"""
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add',
            'https://docs.python.org',
            '-t', 'Python Docs',
            '-T', 'python,docs',
            '-n', 'Official documentation'
        ])

        assert result.exit_code == 0
        assert 'Python Docs' in result.output
        assert 'python' in result.output
        assert 'docs' in result.output

    def test_add_bookmark_invalid_url(self, runner, temp_data_file):
        """测试添加无效 URL"""
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add',
            'not-a-url',
            '-t', 'Test'
        ])

        assert result.exit_code != 0
        assert '无效' in result.output or '错误' in result.output

    def test_add_bookmark_duplicate(self, runner, temp_data_file):
        """测试重复 URL（不强制）"""
        # 添加第一次
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add',
            'https://example.com',
            '-t', 'First'
        ])

        # 尝试添加重复
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add',
            'https://example.com',
            '-t', 'Second'
        ])

        assert result.exit_code != 0
        assert 'URL 已存在' in result.output or '已存在' in result.output

    def test_add_bookmark_duplicate_force(self, runner, temp_data_file):
        """测试重复 URL（强制添加）"""
        # 添加第一次
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add',
            'https://example.com',
            '-t', 'First'
        ])

        # 强制添加重复
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add',
            'https://example.com',
            '-t', 'Second',
            '--force'
        ])

        assert result.exit_code == 0
        assert '书签已添加' in result.output

    def test_list_bookmarks_empty(self, runner, temp_data_file):
        """测试列出书签（空）"""
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'list'
        ])

        assert result.exit_code == 0
        assert '没有找到书签' in result.output or '0 个书签' in result.output

    def test_list_bookmarks(self, runner, temp_data_file):
        """测试列出书签"""
        # 添加几个书签
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example1.com', '-t', 'Example 1', '-T', 'test'
        ])
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example2.com', '-t', 'Example 2', '-T', 'demo'
        ])

        # 列出书签
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'list'
        ])

        assert result.exit_code == 0
        assert '2 个书签' in result.output
        assert 'Example 1' in result.output
        assert 'Example 2' in result.output

    def test_list_bookmarks_with_tag_filter(self, runner, temp_data_file):
        """测试标签筛选"""
        # 添加书签
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://python.org', '-t', 'Python', '-T', 'python'
        ])
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://java.com', '-t', 'Java', '-T', 'java'
        ])

        # 筛选 python 标签
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'list',
            '-T', 'python'
        ])

        assert result.exit_code == 0
        assert 'Python' in result.output
        assert 'Java' not in result.output

    def test_list_bookmarks_sort(self, runner, temp_data_file):
        """测试排序"""
        # 添加书签
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://b.com', '-t', 'B Site'
        ])
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://a.com', '-t', 'A Site'
        ])

        # 按标题排序
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'list',
            '--sort', 'title'
        ])

        assert result.exit_code == 0
        # A Site 应该在 B Site 前面
        a_pos = result.output.find('A Site')
        b_pos = result.output.find('B Site')
        assert a_pos < b_pos

    def test_search_bookmarks(self, runner, temp_data_file):
        """测试搜索"""
        # 添加书签
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://docs.python.org', '-t', 'Python Docs', '-T', 'python'
        ])
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://java.com', '-t', 'Java Site', '-T', 'java'
        ])

        # 搜索 python
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'search',
            'python'
        ])

        assert result.exit_code == 0
        assert 'Python' in result.output
        assert 'Java' not in result.output

    def test_search_bookmarks_no_results(self, runner, temp_data_file):
        """测试搜索无结果"""
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example.com', '-t', 'Example'
        ])

        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'search',
            'nonexistent'
        ])

        assert result.exit_code == 0
        assert '未找到' in result.output or '0 个' in result.output

    def test_show_bookmark(self, runner, temp_data_file):
        """测试显示书签详情"""
        # 添加书签
        add_result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example.com', '-t', 'Example'
        ])

        # 提取 ID（从输出中）
        lines = add_result.output.split('\n')
        id_line = [l for l in lines if 'ID:' in l][0]
        bookmark_id = id_line.split()[-1]

        # 显示详情
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'show',
            bookmark_id
        ])

        assert result.exit_code == 0
        assert 'Example' in result.output
        assert 'example.com' in result.output
        assert '创建时间' in result.output

    def test_show_bookmark_not_found(self, runner, temp_data_file):
        """测试显示不存在的书签"""
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'show',
            'nonexistent'
        ])

        assert result.exit_code != 0
        assert '未找到' in result.output

    def test_edit_bookmark(self, runner, temp_data_file):
        """测试编辑书签"""
        # 添加书签
        add_result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example.com', '-t', 'Original'
        ])

        # 提取 ID
        lines = add_result.output.split('\n')
        id_line = [l for l in lines if 'ID:' in l][0]
        bookmark_id = id_line.split()[-1]

        # 编辑
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'edit',
            bookmark_id,
            '-t', 'Updated'
        ])

        assert result.exit_code == 0
        assert '已更新' in result.output

        # 验证更新
        show_result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'show',
            bookmark_id
        ])
        assert 'Updated' in show_result.output

    def test_edit_bookmark_add_tags(self, runner, temp_data_file):
        """测试添加标签"""
        # 添加书签
        add_result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example.com', '-t', 'Test', '-T', 'tag1'
        ])

        lines = add_result.output.split('\n')
        id_line = [l for l in lines if 'ID:' in l][0]
        bookmark_id = id_line.split()[-1]

        # 添加标签
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'edit',
            bookmark_id,
            '--add-tags', 'tag2,tag3'
        ])

        assert result.exit_code == 0

        # 验证
        show_result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'show',
            bookmark_id
        ])
        assert 'tag1' in show_result.output
        assert 'tag2' in show_result.output
        assert 'tag3' in show_result.output

    def test_delete_bookmark_with_confirm(self, runner, temp_data_file):
        """测试删除书签（带确认）"""
        # 添加书签
        add_result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example.com', '-t', 'Test'
        ])

        lines = add_result.output.split('\n')
        id_line = [l for l in lines if 'ID:' in l][0]
        bookmark_id = id_line.split()[-1]

        # 删除（确认 yes）
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'delete',
            bookmark_id
        ], input='y\n')

        assert result.exit_code == 0
        assert '已删除' in result.output

    def test_delete_bookmark_force(self, runner, temp_data_file):
        """测试删除书签（强制）"""
        # 添加书签
        add_result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example.com', '-t', 'Test'
        ])

        lines = add_result.output.split('\n')
        id_line = [l for l in lines if 'ID:' in l][0]
        bookmark_id = id_line.split()[-1]

        # 强制删除
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'delete',
            bookmark_id,
            '--force'
        ])

        assert result.exit_code == 0
        assert '已删除' in result.output

    def test_delete_bookmark_cancel(self, runner, temp_data_file):
        """测试取消删除"""
        # 添加书签
        add_result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example.com', '-t', 'Test'
        ])

        lines = add_result.output.split('\n')
        id_line = [l for l in lines if 'ID:' in l][0]
        bookmark_id = id_line.split()[-1]

        # 取消删除
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'delete',
            bookmark_id
        ], input='n\n')

        assert result.exit_code == 0
        assert '取消' in result.output or 'cancel' in result.output.lower()

    def test_tags_command(self, runner, temp_data_file):
        """测试列出标签"""
        # 添加书签
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example1.com', '-t', 'Ex1', '-T', 'python,web'
        ])
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example2.com', '-t', 'Ex2', '-T', 'python'
        ])

        # 列出标签
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'tags'
        ])

        assert result.exit_code == 0
        assert 'python' in result.output
        assert 'web' in result.output
        assert '2' in result.output  # python 的计数

    def test_tags_command_sort(self, runner, temp_data_file):
        """测试标签排序"""
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example.com', '-t', 'Test', '-T', 'zzz,aaa'
        ])

        # 按名称排序
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'tags',
            '--sort', 'name'
        ])

        assert result.exit_code == 0
        # aaa 应该在 zzz 前面
        aaa_pos = result.output.find('aaa')
        zzz_pos = result.output.find('zzz')
        assert aaa_pos < zzz_pos

    def test_stats_command(self, runner, temp_data_file):
        """测试统计信息"""
        # 添加几个书签
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example1.com', '-t', 'Ex1', '-T', 'tag1'
        ])
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example2.com', '-t', 'Ex2', '-T', 'tag2'
        ])

        # 查看统计
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'stats'
        ])

        assert result.exit_code == 0
        assert '总书签数' in result.output
        assert '2' in result.output
        assert '标签总数' in result.output

    def test_export_command(self, runner, temp_data_file, tmp_path):
        """测试导出命令"""
        # 添加书签
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example.com', '-t', 'Example', '-T', 'test'
        ])

        # 导出
        output_file = tmp_path / 'export.md'
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'export',
            '-o', str(output_file)
        ])

        assert result.exit_code == 0
        assert '已导出' in result.output
        assert output_file.exists()

        # 验证导出内容
        content = output_file.read_text()
        assert '我的书签' in content
        assert 'Example' in content
        assert 'example.com' in content

    def test_export_command_no_group(self, runner, temp_data_file, tmp_path):
        """测试导出（不分组）"""
        runner.invoke(cli, [
            '--data-file', temp_data_file,
            'add', 'https://example.com', '-t', 'Example', '-T', 'test'
        ])

        output_file = tmp_path / 'export_no_group.md'
        result = runner.invoke(cli, [
            '--data-file', temp_data_file,
            'export',
            '-o', str(output_file),
            '--group-by', 'none'
        ])

        assert result.exit_code == 0
        assert output_file.exists()

    def test_cli_data_file_env_var(self, runner, temp_data_file, monkeypatch):
        """测试环境变量指定数据文件"""
        # 设置环境变量
        monkeypatch.setenv('BOOKMARK_DATA_FILE', temp_data_file)

        # 不使用 --data-file 选项
        result = runner.invoke(cli, [
            'add',
            'https://example.com',
            '-t', 'Test'
        ])

        assert result.exit_code == 0
        assert '书签已添加' in result.output

        # 验证数据保存到正确位置
        assert Path(temp_data_file).exists()
