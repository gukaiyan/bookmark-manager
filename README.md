# Bookmark Manager

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-117%20passed-brightgreen)](tests/)
[![Coverage](https://img.shields.io/badge/coverage-87%25-yellowgreen)](htmlcov/)

一个简洁高效的命令行书签管理工具，帮助你在终端中轻松管理网页书签。

## 为什么选择 Bookmark Manager？

在日常工作中，我们经常需要保存大量网页链接，但浏览器书签管理器往往：
- 难以跨设备同步
- 搜索功能有限
- 无法批量管理
- 不支持导出为文档

Bookmark Manager 提供了一个轻量级的解决方案，让你可以在终端中高效管理书签，并轻松导出为 Markdown 文档。

## ✨ 特性

- ✅ **快速添加**: 支持 URL、标题、标签、备注
- 🔍 **智能搜索**: 多字段模糊搜索，按相关性排序
- 🏷️ **标签管理**: 多标签支持，自动规范化，灵活过滤
- 📝 **导出功能**: 导出为 Markdown 文件（支持按标签分组）
- 💾 **数据安全**: 自动备份（保留最近 10 个），原子写入防止数据损坏
- 🎨 **友好界面**: 彩色输出，表格展示，清晰的错误提示
- 🔑 **短 ID 支持**: 只需 8 位字符即可操作书签
- 🚀 **高性能**: 快速启动，搜索 1000 条书签 < 100ms

## 📦 安装

### 系统要求

- Python 3.8 或更高版本
- pip (Python 包管理器)

### 安装步骤

```bash
# 1. 克隆仓库
git clone https://github.com/yourusername/bookmark-manager.git
cd bookmark-manager

# 2. 创建虚拟环境（推荐）
python3 -m venv venv

# 3. 激活虚拟环境
source venv/bin/activate          # Linux/macOS
# 或者在 Windows 上：
# venv\Scripts\activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 安装为命令行工具
pip install -e .

# 6. 验证安装
bookmark --version
```

### 快速安装（一键脚本）

```bash
curl -sSL https://raw.githubusercontent.com/yourusername/bookmark-manager/main/install.sh | bash
```

## 🚀 快速开始

### 添加你的第一个书签

```bash
bookmark add https://docs.python.org -t "Python Documentation" -T python,docs
```

输出：
```
✓ 书签已添加
  ID:     3f7e9c2a
  标题:   Python Documentation
  URL:    https://docs.python.org
  标签:   python, docs
```

### 查看所有书签

```bash
bookmark list
```

输出：
```
ℹ 共 3 个书签 （排序: 创建时间 倒序）

ID        标题                    URL                         标签
--------  --------------------  --------------------------  ---------------
3f7e9c2a  Python Documentation  https://docs.python.org     python, docs
8a2b4f1c  Flask Web Framework   https://flask.palletspr...  python, web
1d5e8c3f  GitHub                https://github.com          tools, dev
```

### 搜索书签

```bash
bookmark search python
```

输出：
```
ℹ 找到 2 个匹配的书签（关键词: 'python'）

ID        标题                    URL                         标签
--------  --------------------  --------------------------  ---------------
3f7e9c2a  Python Documentation  https://docs.python.org     python, docs
8a2b4f1c  Flask Web Framework   https://flask.palletspr...  python, web
```

### 更多命令

```bash
# 按标签筛选
bookmark list -T python

# 显示书签详情
bookmark show 3f7e9c2a

# 编辑书签（添加标签）
bookmark edit 3f7e9c2a --add-tags favorite

# 删除书签
bookmark delete 3f7e9c2a

# 导出为 Markdown
bookmark export -o my_bookmarks.md

# 查看统计信息
bookmark stats

# 查看所有标签
bookmark tags

# 查看帮助
bookmark --help
```

## 📖 命令参考

### `bookmark add` - 添加书签

添加一个新书签到数据库。

```bash
bookmark add <URL> [OPTIONS]
```

**参数：**
- `URL` - 书签 URL（必需）

**选项：**
- `-t, --title TEXT` - 书签标题（默认使用 URL）
- `-T, --tags TEXT` - 标签，逗号分隔（如 "python,web,docs"）
- `-n, --notes TEXT` - 备注信息
- `-f, --force` - 强制添加（允许重复 URL）

**示例：**
```bash
# 基本用法
bookmark add https://example.com

# 完整选项
bookmark add https://docs.python.org \
  -t "Python 官方文档" \
  -T "python,docs,programming" \
  -n "Python 3.12 官方文档"
```

### `bookmark list` - 列出书签

列出所有书签，支持筛选、排序、分页。

```bash
bookmark list [OPTIONS]
```

**选项：**
- `-T, --tag TEXT` - 按标签筛选（可多次使用，OR 逻辑）
- `-s, --sort FIELD` - 排序字段：`time`|`title`|`url`（默认 time）
- `-r, --reverse` - 倒序排列
- `-l, --limit INT` - 限制显示数量
- `-o, --offset INT` - 跳过前 N 条

**示例：**
```bash
# 列出所有书签
bookmark list

# 按标签筛选
bookmark list -T python

# 多标签筛选（OR）
bookmark list -T python -T web

# 按标题排序
bookmark list --sort title

# 分页显示（每页 10 条）
bookmark list -l 10 -o 0   # 第 1 页
bookmark list -l 10 -o 10  # 第 2 页
```

### `bookmark search` - 搜索书签

全文搜索书签，支持多字段匹配和相关性排序。

```bash
bookmark search <QUERY> [OPTIONS]
```

**参数：**
- `QUERY` - 搜索关键词

**选项：**
- `--in FIELD` - 限制搜索范围：`all`|`title`|`url`|`tags`|`notes`

**示例：**
```bash
# 全文搜索
bookmark search python

# 只在标题中搜索
bookmark search tutorial --in title

# 搜索短语
bookmark search "machine learning"
```

**搜索评分规则：**
- 标题完全匹配：20 分
- 标题开头匹配：15 分
- 标题包含：10 分
- 标签完全匹配：12 分
- 标签部分匹配：8 分
- URL 包含：5 分
- 备注包含：3 分

### `bookmark show` - 显示详情

显示指定书签的完整信息。

```bash
bookmark show <ID>
```

**参数：**
- `ID` - 书签 ID（支持完整 ID 或 8 位短 ID）

**示例：**
```bash
bookmark show 3f7e9c2a
```

### `bookmark edit` - 编辑书签

编辑现有书签的信息。

```bash
bookmark edit <ID> [OPTIONS]
```

**参数：**
- `ID` - 书签 ID

**选项：**
- `-t, --title TEXT` - 修改标题
- `-u, --url TEXT` - 修改 URL
- `-T, --tags TEXT` - 覆盖标签
- `--add-tags TEXT` - 添加标签（保留原有）
- `--remove-tags TEXT` - 移除指定标签
- `-n, --notes TEXT` - 修改备注

**示例：**
```bash
# 修改标题
bookmark edit 3f7e9c2a -t "新标题"

# 添加标签（保留原有标签）
bookmark edit 3f7e9c2a --add-tags "favorite,important"

# 移除标签
bookmark edit 3f7e9c2a --remove-tags "old-tag"

# 同时修改多个字段
bookmark edit 3f7e9c2a \
  -t "Updated Title" \
  --add-tags "new" \
  -n "Updated notes"
```

### `bookmark delete` - 删除书签

删除指定书签（默认需要确认）。

```bash
bookmark delete <ID> [OPTIONS]
```

**参数：**
- `ID` - 书签 ID

**选项：**
- `-f, --force` - 跳过确认提示

**示例：**
```bash
# 交互式删除（有确认提示）
bookmark delete 3f7e9c2a

# 强制删除（无提示）
bookmark delete 3f7e9c2a --force
```

### `bookmark tags` - 列出标签

显示所有标签及其使用次数。

```bash
bookmark tags [OPTIONS]
```

**选项：**
- `-s, --sort FIELD` - 排序：`count`|`name`（默认 count）
- `--min-count INT` - 只显示使用次数 >= N 的标签

**示例：**
```bash
# 列出所有标签（按使用次数）
bookmark tags

# 按名称排序
bookmark tags --sort name

# 只显示常用标签（使用次数 >= 5）
bookmark tags --min-count 5
```

### `bookmark stats` - 统计信息

显示书签数据库的统计信息。

```bash
bookmark stats
```

### `bookmark export` - 导出书签

导出书签为 Markdown 文件。

```bash
bookmark export [OPTIONS]
```

**选项：**
- `-o, --output PATH` - 输出文件路径（默认 bookmarks.md）
- `-g, --group-by FIELD` - 分组方式：`tag`|`none`（默认 tag）

**示例：**
```bash
# 导出到默认文件（按标签分组）
bookmark export

# 指定输出文件
bookmark export -o my_bookmarks.md

# 不分组（按时间排序）
bookmark export --group-by none
```

## 💡 使用场景

### 场景 1：收集学习资源

```bash
# 添加 Python 学习资源
bookmark add https://docs.python.org -t "Python 官方文档" -T python,docs
bookmark add https://realpython.com -t "Real Python" -T python,tutorial
bookmark add https://peps.python.org -t "Python PEPs" -T python,standard

# 查看所有 Python 资源
bookmark list -T python
```

### 场景 2：项目研究

```bash
# 添加项目相关链接
bookmark add https://github.com/pallets/flask -t "Flask" -T python,web,framework
bookmark add https://flask.palletsprojects.com -t "Flask Docs" -T python,web,docs

# 搜索 web 框架相关
bookmark search "web framework"

# 按标签筛选
bookmark list -T web -T framework
```

### 场景 3：团队分享

```bash
# 导出为 Markdown 文档
bookmark export -o team_resources.md

# 分享给团队成员
cat team_resources.md | pbcopy  # macOS
```

## 📂 数据存储

书签数据默认存储在 `~/.bookmarks/` 目录：

```
~/.bookmarks/
├── bookmarks.json      # 主数据文件
└── backups/            # 自动备份
    ├── bookmarks.json.bak.20260324_103000
    ├── bookmarks.json.bak.20260324_110000
    └── ...             # 保留最近 10 个备份
```

**自定义数据路径：**

```bash
# 使用环境变量
export BOOKMARK_DATA_FILE="/path/to/your/bookmarks.json"

# 或使用命令行选项
bookmark --data-file /path/to/bookmarks.json list
```

**数据格式（JSON）：**

```json
{
  "bookmarks": [
    {
      "id": "3f7e9c2a-1234-5678-abcd-1234567890ab",
      "url": "https://docs.python.org",
      "title": "Python Documentation",
      "tags": ["python", "docs"],
      "notes": "Official Python docs",
      "created_at": "2026-03-24T10:30:00Z",
      "updated_at": "2026-03-24T10:30:00Z"
    }
  ],
  "metadata": {
    "version": "1.0.0",
    "last_updated": "2026-03-24T10:30:00Z"
  }
}
```

## 🛠️ 开发指南

### 开发环境设置

```bash
# 1. Fork 并克隆仓库
git clone https://github.com/yourusername/bookmark-manager.git
cd bookmark-manager

# 2. 创建开发分支
git checkout -b feature/your-feature-name

# 3. 安装开发依赖
pip install -r requirements-dev.txt

# 4. 以可编辑模式安装
pip install -e .
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行测试并显示覆盖率
pytest --cov=bookmarks --cov-report=term-missing

# 生成 HTML 覆盖率报告
pytest --cov=bookmarks --cov-report=html
# 然后在浏览器中打开 htmlcov/index.html

# 运行特定测试文件
pytest tests/test_models.py -v

# 运行特定测试用例
pytest tests/test_models.py::TestBookmark::test_create_bookmark -v

# 使用测试脚本（推荐）
./run_tests.sh
```

**测试覆盖率要求：**
- 总体覆盖率：≥ 85%
- 核心模块（models, storage, manager）：≥ 90%

### 代码质量检查

```bash
# 代码格式化（Black）
black bookmarks/ tests/

# 导入排序（isort）
isort bookmarks/ tests/

# 类型检查（mypy）
mypy bookmarks/

# Lint 检查（flake8）
flake8 bookmarks/ tests/

# 一键运行所有检查
make lint
```

### 项目结构说明

```
my-project/
├── bookmarks/              # 主包
│   ├── __init__.py        # 包初始化，定义版本号
│   ├── __main__.py        # 使 python -m bookmarks 可运行
│   ├── cli/               # CLI 层
│   │   ├── main.py       # Click 主入口和全局选项
│   │   ├── commands.py   # 所有子命令实现
│   │   └── formatters.py # 输出格式化（表格、颜色等）
│   ├── core/              # 核心业务逻辑层
│   │   ├── manager.py    # BookmarkManager（CRUD 操作）
│   │   ├── search.py     # SearchEngine（搜索和筛选）
│   │   └── validators.py # 数据验证和规范化
│   ├── storage/           # 存储层
│   │   ├── base.py       # 抽象存储接口
│   │   └── json_storage.py # JSON 实现
│   ├── models/            # 数据模型
│   │   └── bookmark.py   # Bookmark 数据类
│   ├── exporters/         # 导出功能
│   │   └── markdown.py   # Markdown 导出器
│   └── utils/             # 工具函数
│       ├── id_generator.py      # UUID 生成
│       ├── datetime_helper.py   # 时间处理
│       └── file_helper.py       # 文件操作
├── tests/                 # 测试
│   ├── conftest.py       # pytest 配置和 fixtures
│   ├── test_models.py    # 模型测试
│   ├── test_storage.py   # 存储层测试
│   ├── test_utils.py     # 工具函数测试
│   ├── test_validators.py # 验证器测试
│   ├── test_search.py    # 搜索引擎测试
│   ├── test_manager.py   # 管理器测试
│   └── test_cli.py       # CLI 集成测试
├── docs/                  # 文档
│   ├── PRD.md            # 产品需求文档
│   ├── TECH-DESIGN.md    # 技术设计文档
│   └── CHANGELOG.md      # 变更日志
├── requirements.txt       # 生产依赖
├── requirements-dev.txt   # 开发依赖
├── setup.py              # 安装配置
├── pyproject.toml        # 项目配置（black, pytest 等）
├── Makefile              # 开发快捷命令
└── README.md             # 项目说明
```

### 添加新功能

**1. 添加新的存储后端（如 SQLite）：**

```python
# 1. 在 bookmarks/storage/ 创建 sqlite_storage.py
from bookmarks.storage.base import StorageBackend

class SQLiteStorage(StorageBackend):
    def add(self, bookmark):
        # 实现...
        pass

    def get(self, bookmark_id):
        # 实现...
        pass

# 2. 编写测试 tests/test_sqlite_storage.py
# 3. 更新 CLI 以支持新后端
```

**2. 添加新的导出格式（如 HTML）：**

```python
# 1. 在 bookmarks/exporters/ 创建 html.py
def export_to_html(bookmarks, output_file):
    # 实现...
    pass

# 2. 在 CLI commands.py 中添加支持
# 3. 编写测试
```

### 提交代码

```bash
# 1. 确保所有测试通过
pytest

# 2. 确保代码格式正确
black bookmarks/ tests/
isort bookmarks/ tests/

# 3. 提交代码
git add .
git commit -m "feat: add new feature"

# 4. 推送并创建 PR
git push origin feature/your-feature-name
```

**提交信息规范（Conventional Commits）：**
- `feat:` 新功能
- `fix:` Bug 修复
- `docs:` 文档更新
- `style:` 代码格式（不影响功能）
- `refactor:` 重构
- `test:` 测试相关
- `chore:` 构建/工具相关

## 🔧 故障排查

### 常见问题

**Q: 安装时提示 "command not found: bookmark"**

A: 确保已激活虚拟环境并正确安装：
```bash
source venv/bin/activate
pip install -e .
which bookmark  # 应该显示虚拟环境中的路径
```

**Q: 提示 "ModuleNotFoundError: No module named 'bookmarks'"**

A: 检查是否在正确的目录，并确保已安装：
```bash
cd ~/my-project
pip install -e .
```

**Q: 数据文件损坏或丢失**

A: 使用自动备份恢复：
```bash
# 查看备份
ls ~/.bookmarks/backups/

# 恢复备份
cp ~/.bookmarks/backups/bookmarks.json.bak.20260324_103000 \
   ~/.bookmarks/bookmarks.json
```

**Q: 如何迁移数据到其他电脑？**

A: 复制整个 ~/.bookmarks 目录：
```bash
# 在旧电脑上
tar -czf bookmarks-backup.tar.gz ~/.bookmarks/

# 在新电脑上
tar -xzf bookmarks-backup.tar.gz -C ~/
```

**Q: 如何清空所有书签重新开始？**

A: 删除数据文件（会自动创建新文件）：
```bash
rm ~/.bookmarks/bookmarks.json
bookmark list  # 将创建新的空文件
```

**Q: 测试时警告 "datetime.utcnow() is deprecated"**

A: 这个警告已在最新版本修复。如果仍然看到，请更新到最新代码。

### 调试技巧

**查看详细错误信息：**

目前 CLI 会显示友好的错误消息。如需更详细的堆栈跟踪，可以查看源码。

**检查数据完整性：**

```bash
# 验证 JSON 格式
cat ~/.bookmarks/bookmarks.json | python -m json.tool
```

**查看书签数量：**

```bash
bookmark stats
```

## 🎯 路线图

### v1.0 - MVP ✅ (2026-03)
- [x] 基本 CRUD 操作
- [x] 智能搜索和标签管理
- [x] Markdown 导出
- [x] 自动备份
- [x] 完整测试覆盖

### v1.1 - 增强功能（计划中）
- [ ] 浏览器书签导入（Chrome、Firefox、Safari）
- [ ] 自动获取网页标题和描述
- [ ] 配置文件支持
- [ ] URL 有效性检查
- [ ] 批量操作（批量删除、批量标签）

### v1.2 - 高级功能（规划中）
- [ ] HTML 导出格式
- [ ] JSON 导出/导入
- [ ] 标签重命名
- [ ] 书签去重
- [ ] 模糊搜索改进

### v2.0 - 企业级功能（愿景）
- [ ] SQLite 存储后端
- [ ] 全文搜索（FTS5）
- [ ] Web 界面（可选）
- [ ] 云同步支持
- [ ] 多用户支持
- [ ] API 接口

## 🏗️ 技术栈

### 核心依赖
- **Python 3.8+** - 编程语言
- **Click 8.1+** - CLI 框架
- **tabulate 0.9+** - 表格格式化
- **colorama 0.4+** - 跨平台彩色输出
- **validators 0.22+** - URL 验证

### 开发工具
- **pytest 7.4+** - 测试框架
- **pytest-cov 4.1+** - 测试覆盖率
- **black 23.0+** - 代码格式化
- **isort 5.12+** - 导入排序
- **mypy 1.5+** - 静态类型检查
- **flake8 6.1+** - 代码 Lint

### 架构设计
- **分层架构** - CLI → Service → Storage 三层分离
- **抽象接口** - StorageBackend 便于扩展新存储
- **依赖注入** - Manager 接受 Storage 实例
- **数据类** - 使用 @dataclass 简化模型
- **原子操作** - 文件写入使用临时文件+重命名
- **自动备份** - 修改前自动备份，保留 10 个

## ⚡ 性能

Bookmark Manager 设计时注重性能和效率：

- **启动时间**: < 0.1 秒
- **搜索速度**: 1000 条书签 < 100ms
- **数据加载**: 1000 条书签 < 50ms
- **内存占用**: 10000 条书签 < 50MB

**性能测试：**

```bash
# 添加大量测试数据
for i in {1..1000}; do
  bookmark add "https://example.com/$i" -t "Example $i" -T "test"
done

# 测试搜索性能
time bookmark search example

# 测试列表性能
time bookmark list
```

## 🤝 贡献指南

感谢你考虑为 Bookmark Manager 做贡献！

### 如何贡献

1. **Fork 项目** - 点击右上角的 Fork 按钮
2. **创建分支** - `git checkout -b feature/AmazingFeature`
3. **编写代码** - 遵循项目代码规范
4. **编写测试** - 确保测试覆盖率不降低
5. **提交代码** - `git commit -m 'feat: add some AmazingFeature'`
6. **推送分支** - `git push origin feature/AmazingFeature`
7. **创建 PR** - 在 GitHub 上创建 Pull Request

### 代码规范

- 使用 **Black** 进行代码格式化
- 使用 **isort** 排序导入
- 添加 **类型注解**（Type Hints）
- 编写 **文档字符串**（Docstrings）
- 保持 **测试覆盖率** ≥ 85%

### 报告 Bug

在提交 Bug 前，请：

1. 搜索现有 Issues，避免重复
2. 提供详细的复现步骤
3. 包含环境信息（Python 版本、OS 等）
4. 附上错误信息和日志

### 功能建议

欢迎提出新功能建议！请：

1. 描述功能的使用场景
2. 说明为什么需要这个功能
3. 提供可能的实现思路（可选）

## 📄 许可证

本项目采用 **MIT License** 开源。详见 [LICENSE](LICENSE) 文件。

简单来说，你可以：
- ✅ 商业使用
- ✅ 修改代码
- ✅ 分发
- ✅ 私人使用

前提是：
- 📝 保留版权声明和许可证声明

## 🙏 致谢

感谢以下开源项目：

- [Click](https://click.palletsprojects.com/) - 优秀的 Python CLI 框架
- [tabulate](https://pypi.org/project/tabulate/) - 强大的表格格式化库
- [colorama](https://pypi.org/project/colorama/) - 跨平台彩色输出
- [validators](https://pypi.org/project/validators/) - 数据验证工具
- [pytest](https://pytest.org/) - 现代化的 Python 测试框架

特别感谢所有为本项目做出贡献的开发者！

## 📞 联系方式

- **项目主页**: [GitHub](https://github.com/yourusername/bookmark-manager)
- **问题反馈**: [Issues](https://github.com/yourusername/bookmark-manager/issues)
- **讨论交流**: [Discussions](https://github.com/yourusername/bookmark-manager/discussions)

## 📊 项目统计

- **代码行数**: ~3400 行
- **测试用例**: 117 个
- **测试覆盖率**: 87%
- **支持平台**: Linux, macOS, Windows
- **Python 版本**: 3.8+

---

**⭐ 如果这个项目对你有帮助，请给我们一个 Star！**

**Made with ❤️ by the Bookmark Manager team**
