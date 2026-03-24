# 书签管理工具 - 技术设计文档

**版本**: v1.0
**创建时间**: 2026-03-24
**基于**: PRD v1.0

---

## 目录

1. [总体架构](#1-总体架构)
2. [项目结构](#2-项目结构)
3. [数据存储方案](#3-数据存储方案)
4. [CLI 命令接口设计](#4-cli-命令接口设计)
5. [核心模块设计](#5-核心模块设计)
6. [依赖清单](#6-依赖清单)
7. [开发规范](#7-开发规范)

---

## 1. 总体架构

### 1.1 架构原则

- **分层设计**: CLI → Service → Storage，各层职责清晰
- **松耦合**: 通过接口/抽象类隔离实现细节
- **可测试**: 核心逻辑与 I/O 分离，便于单元测试
- **可扩展**: 预留扩展点（存储后端、导入导出格式）

### 1.2 系统架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLI Layer (Click)                        │
│  ┌──────────┬──────────┬──────────┬──────────┬─────────────┐    │
│  │   add    │   list   │  search  │  delete  │  edit/show  │    │
│  │  export  │   tags   │  stats   │  import  │   ...       │    │
│  └────┬─────┴────┬─────┴────┬─────┴────┬─────┴────┬────────┘    │
│       │          │          │          │          │             │
└───────┼──────────┼──────────┼──────────┼──────────┼─────────────┘
        │          │          │          │          │
        ▼          ▼          ▼          ▼          ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Service Layer                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │            BookmarkManager (核心业务逻辑)                   │   │
│  │  - add_bookmark()      - search_bookmarks()              │   │
│  │  - get_bookmarks()     - delete_bookmark()               │   │
│  │  - update_bookmark()   - get_tags()                      │   │
│  │  - validate_url()      - get_statistics()                │   │
│  └────────────────┬─────────────┬──────────────┬─────────────┘   │
│                   │             │              │                 │
└───────────────────┼─────────────┼──────────────┼─────────────────┘
                    │             │              │
        ┌───────────┘             │              └────────────┐
        ▼                         ▼                           ▼
┌──────────────┐         ┌──────────────┐          ┌──────────────┐
│   Storage    │         │    Search    │          │   Exporter   │
│   Interface  │         │    Engine    │          │   (Markdown) │
│              │         │              │          │              │
│  ┌────────┐  │         │  - fuzzy     │          │  - by tags   │
│  │  JSON  │  │         │  - filter    │          │  - by time   │
│  └────────┘  │         │  - sort      │          │  - format    │
│  ┌────────┐  │         └──────────────┘          └──────────────┘
│  │ SQLite │  │
│  └────────┘  │
└──────────────┘
        │
        ▼
┌──────────────────────────────────────────────────────────────────┐
│                       Data Layer                                 │
│  ┌────────────────────┐         ┌──────────────────────┐         │
│  │  bookmarks.json    │   or    │  bookmarks.db        │         │
│  │  (MVP)             │         │  (Future)            │         │
│  └────────────────────┘         └──────────────────────┘         │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│                       Models & Utils                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐     │
│  │ Bookmark │  │   Tag    │  │  Config  │  │  Validators  │     │
│  │  Model   │  │  Helper  │  │  Manager │  │   (URL等)    │     │
│  └──────────┘  └──────────┘  └──────────┘  └──────────────┘     │
└──────────────────────────────────────────────────────────────────┘
```

### 1.3 数据流示例

**添加书签流程**:
```
User Input → CLI (click) → BookmarkManager.add_bookmark()
                              ├─> validate_url()
                              ├─> create Bookmark model
                              └─> Storage.save()
                                    └─> JSON/SQLite write
                                          └─> Atomic file operation
```

**搜索书签流程**:
```
User Query → CLI → BookmarkManager.search_bookmarks()
                     ├─> Storage.get_all()
                     ├─> SearchEngine.filter()
                     ├─> SearchEngine.rank()
                     └─> return results
                           └─> CLI format & display
```

---

## 2. 项目结构

### 2.1 完整目录树

```
~/my-project/
│
├── bookmarks/                    # 主 Python 包
│   ├── __init__.py              # 包初始化，暴露版本号
│   ├── __main__.py              # 入口点：python -m bookmarks
│   │
│   ├── cli/                     # CLI 命令层
│   │   ├── __init__.py
│   │   ├── main.py              # Click 主入口，命令组定义
│   │   ├── commands.py          # 所有子命令实现
│   │   └── formatters.py        # 输出格式化（表格、颜色）
│   │
│   ├── core/                    # 核心业务逻辑
│   │   ├── __init__.py
│   │   ├── manager.py           # BookmarkManager 主类
│   │   ├── search.py            # 搜索引擎（模糊匹配、排序）
│   │   └── validators.py        # URL、标签验证逻辑
│   │
│   ├── storage/                 # 数据存储层
│   │   ├── __init__.py
│   │   ├── base.py              # 存储接口（抽象基类）
│   │   ├── json_storage.py      # JSON 文件存储实现
│   │   ├── sqlite_storage.py    # SQLite 存储实现（v2.0）
│   │   └── migration.py         # 数据迁移工具
│   │
│   ├── models/                  # 数据模型
│   │   ├── __init__.py
│   │   ├── bookmark.py          # Bookmark 类（dataclass）
│   │   └── config.py            # 配置模型
│   │
│   ├── exporters/               # 导出功能
│   │   ├── __init__.py
│   │   ├── markdown.py          # Markdown 导出器
│   │   └── html.py              # HTML 导出器（v2.0）
│   │
│   ├── importers/               # 导入功能（P2）
│   │   ├── __init__.py
│   │   ├── chrome.py            # Chrome 书签导入
│   │   └── firefox.py           # Firefox 书签导入
│   │
│   └── utils/                   # 工具函数
│       ├── __init__.py
│       ├── id_generator.py      # UUID / 短 ID 生成
│       ├── datetime_helper.py   # 时间格式化
│       └── file_helper.py       # 文件操作（原子写入、备份）
│
├── tests/                       # 测试目录
│   ├── __init__.py
│   ├── conftest.py              # pytest 配置和 fixtures
│   ├── test_models.py           # 模型测试
│   ├── test_storage.py          # 存储层测试
│   ├── test_manager.py          # 业务逻辑测试
│   ├── test_search.py           # 搜索测试
│   ├── test_cli.py              # CLI 集成测试
│   └── fixtures/                # 测试数据
│       └── sample_bookmarks.json
│
├── docs/                        # 文档
│   ├── PRD.md                   # 产品需求文档
│   ├── TECH-DESIGN.md           # 技术设计文档（本文档）
│   ├── API.md                   # 内部 API 文档
│   ├── USER_GUIDE.md            # 用户手册
│   └── CHANGELOG.md             # 版本更新日志
│
├── scripts/                     # 辅助脚本
│   ├── install.sh               # 安装脚本
│   ├── migrate_to_sqlite.py     # 数据迁移脚本
│   └── benchmark.py             # 性能测试
│
├── .github/                     # GitHub 配置（如果开源）
│   └── workflows/
│       └── tests.yml            # CI/CD 配置
│
├── data/                        # 数据目录（.gitignore）
│   ├── bookmarks.json           # 主数据文件
│   ├── backups/                 # 自动备份
│   │   └── bookmarks.json.bak.20260324
│   └── config.json              # 用户配置
│
├── .gitignore                   # Git 忽略文件
├── .editorconfig                # 编辑器配置
├── requirements.txt             # 生产依赖
├── requirements-dev.txt         # 开发依赖（pytest, mypy, black）
├── setup.py                     # 安装配置
├── pyproject.toml               # 现代 Python 项目配置
├── README.md                    # 项目说明
├── LICENSE                      # 许可证
└── Makefile                     # 快捷命令（可选）
```

### 2.2 关键文件说明

| 文件路径 | 职责 | 关键内容 |
|---------|------|---------|
| `bookmarks/cli/main.py` | CLI 入口 | Click 命令组、全局选项 |
| `bookmarks/core/manager.py` | 业务逻辑核心 | BookmarkManager 类，所有业务方法 |
| `bookmarks/storage/base.py` | 存储接口定义 | 抽象基类，定义 CRUD 接口 |
| `bookmarks/storage/json_storage.py` | JSON 存储实现 | 原子写入、备份、恢复 |
| `bookmarks/models/bookmark.py` | 数据模型 | Bookmark dataclass，序列化 |
| `bookmarks/utils/file_helper.py` | 文件工具 | 原子写入、备份创建 |
| `setup.py` | 安装脚本 | 定义 `bookmark` 命令入口 |

---

## 3. 数据存储方案

### 3.1 存储技术选型

#### 方案对比

| 维度 | JSON 文件 | SQLite |
|------|----------|--------|
| **实现复杂度** | ⭐ 低 | ⭐⭐ 中 |
| **性能（< 1000 条）** | ⭐⭐⭐ 好 | ⭐⭐⭐ 好 |
| **性能（> 10000 条）** | ⭐ 差 | ⭐⭐⭐ 优秀 |
| **全文搜索** | ⭐ 手动实现 | ⭐⭐⭐ FTS5 支持 |
| **并发安全** | ⭐ 需手动处理 | ⭐⭐⭐ 内置锁 |
| **人类可读性** | ⭐⭐⭐ 优秀 | ⭐ 二进制 |
| **调试友好** | ⭐⭐⭐ 直接编辑 | ⭐⭐ 需工具 |
| **备份/迁移** | ⭐⭐⭐ 简单复制 | ⭐⭐ 需导出 |
| **依赖** | ⭐⭐⭐ 无（标准库） | ⭐⭐⭐ 无（标准库） |

#### 决策

**v1.0 (MVP)**: JSON 文件
**v2.0 (扩展)**: SQLite，保持 JSON 导入导出能力

**理由**:
- MVP 阶段用户数据量小（< 1000 条），JSON 性能足够
- JSON 便于调试、备份、手动编辑
- 设计存储抽象层，未来迁移到 SQLite 成本低
- 可提供 JSON ↔ SQLite 迁移工具

### 3.2 JSON 存储设计

#### 文件位置
```
~/.bookmarks/bookmarks.json      # 主数据文件
~/.bookmarks/backups/            # 自动备份目录
~/.bookmarks/config.json         # 配置文件
```

#### 数据结构

```json
{
  "version": "1.0",
  "metadata": {
    "created_at": "2026-03-24T10:30:00Z",
    "updated_at": "2026-03-24T15:45:00Z",
    "total_count": 2,
    "tags_count": 4
  },
  "bookmarks": [
    {
      "id": "3f7e9c2a-1234-5678-abcd-1234567890ab",
      "short_id": "3f7e9c2a",
      "url": "https://docs.python.org/3/",
      "title": "Python 3 Documentation",
      "tags": ["python", "docs", "programming"],
      "created_at": "2026-03-24T10:30:00Z",
      "updated_at": "2026-03-24T10:30:00Z",
      "notes": ""
    },
    {
      "id": "8a2b4f1c-5678-9012-efgh-5678901234cd",
      "short_id": "8a2b4f1c",
      "url": "https://flask.palletsprojects.com/",
      "title": "Flask Web Framework",
      "tags": ["python", "web", "flask"],
      "created_at": "2026-03-20T08:15:00Z",
      "updated_at": "2026-03-22T14:20:00Z",
      "notes": "Lightweight web framework"
    }
  ]
}
```

#### 数据完整性保障

**原子写入**（避免数据损坏）:
```python
def atomic_write(filepath, data):
    """原子写入文件，防止中途失败导致数据损坏"""
    temp_file = filepath + '.tmp'

    # 1. 写入临时文件
    with open(temp_file, 'w') as f:
        json.dump(data, f, indent=2)

    # 2. 原子重命名（操作系统保证原子性）
    os.replace(temp_file, filepath)
```

**自动备份**（每次修改前）:
```python
def backup_before_write(filepath):
    """修改前创建备份"""
    if os.path.exists(filepath):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = f"{filepath}.bak.{timestamp}"
        shutil.copy2(filepath, backup_path)

        # 保留最近 10 个备份
        cleanup_old_backups(backup_dir, keep=10)
```

**数据校验**（读取时）:
```python
def validate_data(data):
    """验证数据结构完整性"""
    required_keys = ['version', 'metadata', 'bookmarks']
    if not all(key in data for key in required_keys):
        raise DataCorruptionError("Missing required keys")

    # 验证每个书签的必填字段
    for bookmark in data['bookmarks']:
        validate_bookmark(bookmark)
```

### 3.3 SQLite 存储设计（v2.0）

#### 表结构

```sql
-- 书签表
CREATE TABLE bookmarks (
    id TEXT PRIMARY KEY,              -- UUID
    url TEXT NOT NULL,
    title TEXT NOT NULL,
    notes TEXT,
    created_at TEXT NOT NULL,         -- ISO-8601 格式
    updated_at TEXT NOT NULL,
    UNIQUE(url)                       -- 可选：防止重复 URL
);

-- 标签表
CREATE TABLE tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

-- 书签-标签关联表（多对多）
CREATE TABLE bookmark_tags (
    bookmark_id TEXT NOT NULL,
    tag_id INTEGER NOT NULL,
    PRIMARY KEY (bookmark_id, tag_id),
    FOREIGN KEY (bookmark_id) REFERENCES bookmarks(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
);

-- 全文搜索表（FTS5）
CREATE VIRTUAL TABLE bookmarks_fts USING fts5(
    url,
    title,
    tags,
    content=bookmarks,
    content_rowid=id
);

-- 索引
CREATE INDEX idx_bookmarks_created_at ON bookmarks(created_at DESC);
CREATE INDEX idx_bookmarks_updated_at ON bookmarks(updated_at DESC);
CREATE INDEX idx_tags_name ON tags(name);
```

### 3.4 存储抽象层设计

```python
# bookmarks/storage/base.py
from abc import ABC, abstractmethod
from typing import List, Optional
from bookmarks.models.bookmark import Bookmark

class StorageBackend(ABC):
    """存储后端抽象接口"""

    @abstractmethod
    def add(self, bookmark: Bookmark) -> None:
        """添加书签"""
        pass

    @abstractmethod
    def get(self, bookmark_id: str) -> Optional[Bookmark]:
        """获取单个书签"""
        pass

    @abstractmethod
    def get_all(self) -> List[Bookmark]:
        """获取所有书签"""
        pass

    @abstractmethod
    def update(self, bookmark: Bookmark) -> None:
        """更新书签"""
        pass

    @abstractmethod
    def delete(self, bookmark_id: str) -> bool:
        """删除书签"""
        pass

    @abstractmethod
    def search(self, query: str) -> List[Bookmark]:
        """搜索书签"""
        pass

    @abstractmethod
    def filter_by_tags(self, tags: List[str]) -> List[Bookmark]:
        """按标签筛选"""
        pass
```

**使用示例**:
```python
# 业务代码不关心具体存储实现
storage = get_storage()  # 返回 JSONStorage 或 SQLiteStorage
bookmarks = storage.get_all()
```

---

## 4. CLI 命令接口设计

### 4.1 命令层级结构

```
bookmark                          # 主命令
├── add <URL> [OPTIONS]          # 添加书签
├── list [OPTIONS]               # 列出书签
├── search <QUERY>               # 搜索书签
├── delete <ID>                  # 删除书签
├── edit <ID> [OPTIONS]          # 编辑书签
├── show <ID>                    # 显示书签详情
├── tags                         # 列出所有标签
├── export [OPTIONS]             # 导出书签
├── import <FILE> [OPTIONS]      # 导入书签（P2）
├── stats                        # 统计信息
├── config [OPTIONS]             # 配置管理（P2）
└── --version / --help           # 版本和帮助
```

### 4.2 详细命令规格

#### 全局选项

```bash
bookmark [GLOBAL_OPTIONS] <COMMAND> [ARGS]

Global Options:
  -h, --help           显示帮助信息
  -v, --version        显示版本号
  -c, --config PATH    指定配置文件路径（默认 ~/.bookmarks/config.json）
  --data-dir PATH      指定数据目录（默认 ~/.bookmarks/）
  --no-color           禁用彩色输出
  --debug              显示调试信息
```

#### 4.2.1 bookmark add

```bash
bookmark add <URL> [OPTIONS]

添加新书签到数据库

Arguments:
  URL                  书签的 URL 地址（必填）

Options:
  -t, --title TEXT     书签标题（默认使用 URL）
  -T, --tags TEXT      标签，逗号分隔（如：python,web,tutorial）
  -n, --notes TEXT     备注信息
  --fetch-title        自动从网页获取标题（P2，需联网）
  -f, --force          强制添加（即使 URL 已存在）
  -h, --help           显示此帮助信息

Examples:
  # 基本用法
  bookmark add https://docs.python.org

  # 指定标题和标签
  bookmark add https://docs.python.org -t "Python Docs" -T python,docs

  # 添加备注
  bookmark add https://example.com -n "需要稍后阅读"

  # 自动获取标题（P2）
  bookmark add https://docs.python.org --fetch-title
```

**输出格式**:
```
✓ 书签已添加
  ID: 3f7e9c2a
  标题: Python Docs
  URL: https://docs.python.org
  标签: python, docs
```

#### 4.2.2 bookmark list

```bash
bookmark list [OPTIONS]

列出所有书签或按条件筛选

Options:
  -T, --tag TEXT       按标签筛选（可多次使用）
  -s, --sort FIELD     排序字段：time|title|url（默认：time）
  -r, --reverse        倒序排列
  -l, --limit INT      限制显示数量
  -o, --offset INT     跳过前 N 条
  --format FORMAT      输出格式：table|list|json（默认：table）
  -h, --help

Examples:
  # 列出所有书签
  bookmark list

  # 按标签筛选
  bookmark list -T python
  bookmark list -T python -T web  # 包含 python 或 web 标签

  # 按标题排序
  bookmark list --sort title

  # 显示最近添加的 10 条
  bookmark list --sort time -l 10

  # JSON 格式输出（用于脚本集成）
  bookmark list --format json
```

**输出格式（table）**:
```
共 3 个书签

┌──────────┬─────────────────────┬───────────────────────────────┬──────────────┐
│ ID       │ 标题                │ URL                           │ 标签         │
├──────────┼─────────────────────┼───────────────────────────────┼──────────────┤
│ 3f7e9c2a │ Python Docs         │ https://docs.python.org       │ python, docs │
│ 8a2b4f1c │ Flask Tutorial      │ https://flask.palletsproje... │ python, web  │
│ 1d5e8c3f │ GitHub              │ https://github.com            │ tools, dev   │
└──────────┴─────────────────────┴───────────────────────────────┴──────────────┘
```

#### 4.2.3 bookmark search

```bash
bookmark search <QUERY> [OPTIONS]

在书签中搜索关键词（标题、URL、标签）

Arguments:
  QUERY                搜索关键词（支持空格分隔多个词）

Options:
  --in FIELD           搜索范围：title|url|tags|all（默认：all）
  -i, --ignore-case    区分大小写（默认不区分）
  --regex              使用正则表达式（P2）
  -l, --limit INT      限制结果数量
  -h, --help

Examples:
  # 基本搜索
  bookmark search python

  # 只在标题中搜索
  bookmark search "machine learning" --in title

  # 限制结果
  bookmark search tutorial -l 5
```

**输出格式**:
```
找到 2 个匹配的书签（关键词: python）

┌──────────┬─────────────────────┬───────────────────────────────┬──────────────┐
│ ID       │ 标题                │ URL                           │ 标签         │
├──────────┼─────────────────────┼───────────────────────────────┼──────────────┤
│ 3f7e9c2a │ Python Docs         │ https://docs.python.org       │ python, docs │
│ 8a2b4f1c │ Flask Tutorial      │ https://flask.palletsproje... │ python, web  │
└──────────┴─────────────────────┴───────────────────────────────┴──────────────┘
```

#### 4.2.4 bookmark delete

```bash
bookmark delete <ID> [OPTIONS]

删除指定书签

Arguments:
  ID                   书签 ID（完整或短 ID）

Options:
  -f, --force          跳过确认提示
  -h, --help

Examples:
  # 删除书签（带确认）
  bookmark delete 3f7e9c2a

  # 强制删除（不确认）
  bookmark delete 3f7e9c2a --force
```

**输出格式（需确认）**:
```
即将删除以下书签:
  ID: 3f7e9c2a
  标题: Python Docs
  URL: https://docs.python.org
  标签: python, docs
  创建时间: 2026-03-20 10:30

确认删除? [y/N]: y
✓ 书签已删除
```

#### 4.2.5 bookmark edit

```bash
bookmark edit <ID> [OPTIONS]

编辑现有书签

Arguments:
  ID                   书签 ID

Options:
  -t, --title TEXT     修改标题
  -u, --url TEXT       修改 URL
  -T, --tags TEXT      修改标签（会覆盖原有标签）
  --add-tags TEXT      添加标签（保留原有标签）
  --remove-tags TEXT   移除标签
  -n, --notes TEXT     修改备注
  -h, --help

Examples:
  # 修改标题
  bookmark edit 3f7e9c2a -t "Official Python Documentation"

  # 覆盖标签
  bookmark edit 3f7e9c2a -T python,docs,official

  # 添加标签（不覆盖）
  bookmark edit 3f7e9c2a --add-tags favorite

  # 同时修改多个字段
  bookmark edit 3f7e9c2a -t "New Title" --add-tags tutorial
```

#### 4.2.6 bookmark show

```bash
bookmark show <ID>

显示书签详细信息

Arguments:
  ID                   书签 ID

Examples:
  bookmark show 3f7e9c2a
```

**输出格式**:
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
书签详情
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ID:          3f7e9c2a-1234-5678-abcd-1234567890ab
标题:        Python 3 Documentation
URL:         https://docs.python.org/3/
标签:        python, docs, programming
备注:        官方文档，包含标准库参考

创建时间:    2026-03-20 10:30:00
更新时间:    2026-03-22 14:20:00

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

#### 4.2.7 bookmark tags

```bash
bookmark tags [OPTIONS]

列出所有标签及使用次数

Options:
  -s, --sort FIELD     排序：name|count（默认：count）
  -r, --reverse        倒序
  --min-count INT      只显示使用次数 >= N 的标签
  -h, --help

Examples:
  bookmark tags
  bookmark tags --sort name
  bookmark tags --min-count 5
```

**输出格式**:
```
共使用 8 个标签:

┌──────────────┬────────┐
│ 标签         │ 数量   │
├──────────────┼────────┤
│ python       │ 15     │
│ web          │ 12     │
│ docs         │ 10     │
│ tutorial     │ 8      │
│ tools        │ 6      │
│ dev          │ 5      │
│ ai           │ 3      │
│ database     │ 2      │
└──────────────┴────────┘
```

#### 4.2.8 bookmark export

```bash
bookmark export [OPTIONS]

导出书签为 Markdown 或其他格式

Options:
  -o, --output PATH    输出文件路径（默认：bookmarks.md）
  -f, --format FORMAT  导出格式：markdown|html|json（默认：markdown）
  -g, --group-by FIELD 分组方式：tag|none（默认：tag）
  -T, --tag TEXT       只导出指定标签的书签
  --template PATH      自定义模板文件（P2）
  -h, --help

Examples:
  # 导出为 Markdown（按标签分组）
  bookmark export -o my_bookmarks.md

  # 不分组
  bookmark export --group-by none

  # 导出为 HTML
  bookmark export -f html -o bookmarks.html

  # 只导出 python 标签的书签
  bookmark export -T python -o python_bookmarks.md
```

#### 4.2.9 bookmark stats

```bash
bookmark stats

显示书签统计信息

Examples:
  bookmark stats
```

**输出格式**:
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
书签统计
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

总书签数:        156
标签总数:        23
平均每书签标签数: 2.3

最早书签:        2025-01-15 08:30:00
最新书签:        2026-03-24 15:45:00

热门标签 Top 5:
  1. python (45)
  2. web (32)
  3. docs (28)
  4. tutorial (21)
  5. tools (18)

数据文件:        ~/.bookmarks/bookmarks.json
文件大小:        128.5 KB
最后备份:        2026-03-24 15:40:00

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 4.3 CLI 设计规范

#### 命令风格参考

借鉴优秀 CLI 工具的设计：

| 工具 | 借鉴点 |
|------|--------|
| **git** | 子命令结构、简洁的选项命名、详细帮助 |
| **docker** | 命令分组、一致的参数格式 |
| **npm** | 友好的输出格式、彩色提示 |
| **ripgrep (rg)** | 快速搜索、智能默认值 |

#### 设计原则

1. **一致性**:
   - 短选项用单字母（`-t`），长选项用完整单词（`--title`）
   - 布尔选项默认 False（如 `--force`）
   - 常用操作用短命令（`add`, `list`）

2. **友好的默认值**:
   - `bookmark list` 默认按时间倒序
   - `bookmark add` 标题默认为 URL
   - 搜索默认不区分大小写

3. **渐进式信息披露**:
   - 基础命令简单易用
   - 高级选项按需使用
   - 详细帮助用 `--help`

4. **错误处理**:
   - 清晰的错误信息
   - 提供修复建议
   - 异常情况有退出码

**错误信息示例**:
```bash
$ bookmark delete invalid-id

✗ 错误: 未找到 ID 为 'invalid-id' 的书签

建议:
  - 使用 'bookmark list' 查看所有书签
  - 使用 'bookmark search' 搜索书签
  - ID 应为 8 位或完整 UUID 格式
```

---

## 5. 核心模块设计

### 5.1 数据模型（models/bookmark.py）

```python
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Optional
import uuid

@dataclass
class Bookmark:
    """书签数据模型"""

    url: str
    title: str
    tags: List[str] = field(default_factory=list)
    notes: str = ""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + 'Z')
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + 'Z')

    @property
    def short_id(self) -> str:
        """返回短 ID（前 8 位）"""
        return self.id[:8]

    def to_dict(self) -> dict:
        """转换为字典"""
        data = asdict(self)
        data['short_id'] = self.short_id
        return data

    @classmethod
    def from_dict(cls, data: dict) -> 'Bookmark':
        """从字典创建实例"""
        # 移除可能存在的派生字段
        data.pop('short_id', None)
        return cls(**data)

    def update_timestamp(self):
        """更新修改时间"""
        self.updated_at = datetime.utcnow().isoformat() + 'Z'

    def has_tag(self, tag: str) -> bool:
        """检查是否包含指定标签（不区分大小写）"""
        return tag.lower() in [t.lower() for t in self.tags]

    def add_tags(self, *tags: str):
        """添加标签（去重）"""
        for tag in tags:
            if not self.has_tag(tag):
                self.tags.append(tag.lower())
        self.update_timestamp()

    def remove_tags(self, *tags: str):
        """移除标签"""
        tags_lower = [t.lower() for t in tags]
        self.tags = [t for t in self.tags if t.lower() not in tags_lower]
        self.update_timestamp()

    def __str__(self) -> str:
        return f"[{self.short_id}] {self.title} - {self.url}"
```

### 5.2 业务逻辑层（core/manager.py）

```python
from typing import List, Optional, Dict
from bookmarks.models.bookmark import Bookmark
from bookmarks.storage.base import StorageBackend
from bookmarks.core.search import SearchEngine
from bookmarks.core.validators import validate_url, normalize_tags

class BookmarkManager:
    """书签管理核心类"""

    def __init__(self, storage: StorageBackend):
        self.storage = storage
        self.search_engine = SearchEngine()

    def add_bookmark(
        self,
        url: str,
        title: Optional[str] = None,
        tags: Optional[List[str]] = None,
        notes: str = "",
        force: bool = False
    ) -> Bookmark:
        """
        添加书签

        Args:
            url: 书签 URL
            title: 标题（默认使用 URL）
            tags: 标签列表
            notes: 备注
            force: 是否强制添加（即使 URL 已存在）

        Returns:
            创建的 Bookmark 对象

        Raises:
            ValueError: URL 格式无效或已存在（非强制模式）
        """
        # 验证 URL
        if not validate_url(url):
            raise ValueError(f"无效的 URL: {url}")

        # 检查重复（除非强制添加）
        if not force:
            existing = self.find_by_url(url)
            if existing:
                raise ValueError(
                    f"URL 已存在（ID: {existing.short_id}）\n"
                    f"使用 --force 强制添加或 'edit' 命令更新"
                )

        # 创建书签
        bookmark = Bookmark(
            url=url,
            title=title or url,
            tags=normalize_tags(tags or []),
            notes=notes
        )

        # 保存
        self.storage.add(bookmark)
        return bookmark

    def get_bookmark(self, bookmark_id: str) -> Optional[Bookmark]:
        """
        获取书签（支持短 ID）

        Args:
            bookmark_id: 完整 ID 或短 ID（前 8 位）
        """
        # 如果是短 ID，查找匹配的完整 ID
        if len(bookmark_id) == 8:
            all_bookmarks = self.storage.get_all()
            matches = [b for b in all_bookmarks if b.id.startswith(bookmark_id)]

            if len(matches) == 0:
                return None
            elif len(matches) > 1:
                raise ValueError(f"短 ID '{bookmark_id}' 匹配多个书签，请使用完整 ID")
            else:
                return matches[0]

        return self.storage.get(bookmark_id)

    def search_bookmarks(
        self,
        query: str,
        search_in: List[str] = None
    ) -> List[Bookmark]:
        """
        搜索书签

        Args:
            query: 搜索关键词
            search_in: 搜索范围 ['title', 'url', 'tags']，默认全部

        Returns:
            匹配的书签列表（按相关性排序）
        """
        all_bookmarks = self.storage.get_all()
        return self.search_engine.search(all_bookmarks, query, search_in)

    def list_bookmarks(
        self,
        tags: Optional[List[str]] = None,
        sort_by: str = 'created_at',
        reverse: bool = True,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[Bookmark]:
        """
        列出书签

        Args:
            tags: 标签过滤（OR 关系）
            sort_by: 排序字段
            reverse: 是否倒序
            limit: 限制数量
            offset: 跳过数量
        """
        bookmarks = self.storage.get_all()

        # 标签过滤
        if tags:
            bookmarks = [
                b for b in bookmarks
                if any(b.has_tag(tag) for tag in tags)
            ]

        # 排序
        bookmarks = self._sort_bookmarks(bookmarks, sort_by, reverse)

        # 分页
        if offset:
            bookmarks = bookmarks[offset:]
        if limit:
            bookmarks = bookmarks[:limit]

        return bookmarks

    def update_bookmark(
        self,
        bookmark_id: str,
        title: Optional[str] = None,
        url: Optional[str] = None,
        tags: Optional[List[str]] = None,
        add_tags: Optional[List[str]] = None,
        remove_tags: Optional[List[str]] = None,
        notes: Optional[str] = None
    ) -> Bookmark:
        """更新书签"""
        bookmark = self.get_bookmark(bookmark_id)
        if not bookmark:
            raise ValueError(f"未找到 ID 为 '{bookmark_id}' 的书签")

        if title is not None:
            bookmark.title = title
        if url is not None:
            if not validate_url(url):
                raise ValueError(f"无效的 URL: {url}")
            bookmark.url = url
        if tags is not None:
            bookmark.tags = normalize_tags(tags)
        if add_tags:
            bookmark.add_tags(*add_tags)
        if remove_tags:
            bookmark.remove_tags(*remove_tags)
        if notes is not None:
            bookmark.notes = notes

        bookmark.update_timestamp()
        self.storage.update(bookmark)
        return bookmark

    def delete_bookmark(self, bookmark_id: str) -> Bookmark:
        """删除书签"""
        bookmark = self.get_bookmark(bookmark_id)
        if not bookmark:
            raise ValueError(f"未找到 ID 为 '{bookmark_id}' 的书签")

        self.storage.delete(bookmark.id)
        return bookmark

    def get_all_tags(self) -> Dict[str, int]:
        """
        获取所有标签及使用次数

        Returns:
            {tag_name: count} 字典
        """
        tag_counts = {}
        for bookmark in self.storage.get_all():
            for tag in bookmark.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        return tag_counts

    def get_statistics(self) -> dict:
        """获取统计信息"""
        bookmarks = self.storage.get_all()

        if not bookmarks:
            return {
                'total_bookmarks': 0,
                'total_tags': 0,
                'avg_tags_per_bookmark': 0,
                'earliest_bookmark': None,
                'latest_bookmark': None
            }

        tag_counts = self.get_all_tags()
        total_tag_usages = sum(len(b.tags) for b in bookmarks)

        sorted_by_time = sorted(bookmarks, key=lambda b: b.created_at)

        return {
            'total_bookmarks': len(bookmarks),
            'total_tags': len(tag_counts),
            'avg_tags_per_bookmark': total_tag_usages / len(bookmarks),
            'earliest_bookmark': sorted_by_time[0].created_at,
            'latest_bookmark': sorted_by_time[-1].created_at,
            'top_tags': sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        }

    def find_by_url(self, url: str) -> Optional[Bookmark]:
        """通过 URL 查找书签"""
        for bookmark in self.storage.get_all():
            if bookmark.url == url:
                return bookmark
        return None

    def _sort_bookmarks(
        self,
        bookmarks: List[Bookmark],
        sort_by: str,
        reverse: bool
    ) -> List[Bookmark]:
        """内部排序方法"""
        sort_key_map = {
            'created_at': lambda b: b.created_at,
            'updated_at': lambda b: b.updated_at,
            'title': lambda b: b.title.lower(),
            'url': lambda b: b.url.lower()
        }

        if sort_by not in sort_key_map:
            raise ValueError(f"无效的排序字段: {sort_by}")

        return sorted(bookmarks, key=sort_key_map[sort_by], reverse=reverse)
```

### 5.3 搜索引擎（core/search.py）

```python
from typing import List
from bookmarks.models.bookmark import Bookmark

class SearchEngine:
    """书签搜索引擎"""

    def search(
        self,
        bookmarks: List[Bookmark],
        query: str,
        search_in: List[str] = None
    ) -> List[Bookmark]:
        """
        模糊搜索书签

        Args:
            bookmarks: 书签列表
            query: 搜索关键词
            search_in: 搜索范围（默认 ['title', 'url', 'tags']）

        Returns:
            匹配的书签列表（按相关性排序）
        """
        if not query:
            return bookmarks

        search_in = search_in or ['title', 'url', 'tags']
        query_lower = query.lower()

        results = []
        for bookmark in bookmarks:
            score = self._calculate_score(bookmark, query_lower, search_in)
            if score > 0:
                results.append((bookmark, score))

        # 按相关性排序
        results.sort(key=lambda x: x[1], reverse=True)
        return [bookmark for bookmark, score in results]

    def _calculate_score(
        self,
        bookmark: Bookmark,
        query: str,
        search_in: List[str]
    ) -> float:
        """
        计算相关性得分

        评分规则:
        - 完全匹配: 10 分
        - 标题包含: 5 分
        - URL 包含: 3 分
        - 标签匹配: 4 分
        - 备注包含: 2 分
        """
        score = 0.0

        if 'title' in search_in:
            title_lower = bookmark.title.lower()
            if query == title_lower:
                score += 10
            elif query in title_lower:
                score += 5

        if 'url' in search_in:
            url_lower = bookmark.url.lower()
            if query in url_lower:
                score += 3

        if 'tags' in search_in:
            for tag in bookmark.tags:
                if query in tag.lower():
                    score += 4

        if 'notes' in search_in:
            if query in bookmark.notes.lower():
                score += 2

        return score
```

### 5.4 存储层（storage/json_storage.py）

```python
import json
import os
from pathlib import Path
from typing import List, Optional
from bookmarks.storage.base import StorageBackend
from bookmarks.models.bookmark import Bookmark
from bookmarks.utils.file_helper import atomic_write, create_backup

class JSONStorage(StorageBackend):
    """JSON 文件存储实现"""

    def __init__(self, data_file: str):
        self.data_file = Path(data_file)
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_data_file()

    def _ensure_data_file(self):
        """确保数据文件存在"""
        if not self.data_file.exists():
            self._write_data({
                'version': '1.0',
                'metadata': {
                    'created_at': datetime.utcnow().isoformat() + 'Z',
                    'updated_at': datetime.utcnow().isoformat() + 'Z',
                    'total_count': 0
                },
                'bookmarks': []
            })

    def add(self, bookmark: Bookmark) -> None:
        """添加书签"""
        data = self._read_data()
        data['bookmarks'].append(bookmark.to_dict())
        data['metadata']['total_count'] = len(data['bookmarks'])
        data['metadata']['updated_at'] = datetime.utcnow().isoformat() + 'Z'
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
        """更新书签"""
        data = self._read_data()
        for i, b_dict in enumerate(data['bookmarks']):
            if b_dict['id'] == bookmark.id:
                data['bookmarks'][i] = bookmark.to_dict()
                data['metadata']['updated_at'] = datetime.utcnow().isoformat() + 'Z'
                self._write_data(data)
                return
        raise ValueError(f"Bookmark {bookmark.id} not found")

    def delete(self, bookmark_id: str) -> bool:
        """删除书签"""
        data = self._read_data()
        original_count = len(data['bookmarks'])
        data['bookmarks'] = [b for b in data['bookmarks'] if b['id'] != bookmark_id]

        if len(data['bookmarks']) < original_count:
            data['metadata']['total_count'] = len(data['bookmarks'])
            data['metadata']['updated_at'] = datetime.utcnow().isoformat() + 'Z'
            self._write_data(data)
            return True
        return False

    def _read_data(self) -> dict:
        """读取数据文件"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise DataCorruptionError(f"数据文件损坏: {e}")

    def _write_data(self, data: dict):
        """写入数据文件（原子操作）"""
        # 创建备份
        if self.data_file.exists():
            create_backup(self.data_file)

        # 原子写入
        atomic_write(self.data_file, data)
```

---

## 6. 依赖清单

### 6.1 生产依赖（requirements.txt）

```
# CLI 框架
click>=8.1.0

# 终端表格显示
tabulate>=0.9.0

# 彩色输出
colorama>=0.4.6

# 数据验证（可选，用于 URL 验证）
validators>=0.22.0

# HTTP 请求（P2 功能：自动获取标题）
requests>=2.31.0
beautifulsoup4>=4.12.0
lxml>=4.9.0
```

### 6.2 开发依赖（requirements-dev.txt）

```
# 测试框架
pytest>=7.4.0
pytest-cov>=4.1.0

# 代码格式化
black>=23.9.0
isort>=5.12.0

# 类型检查
mypy>=1.5.0

# 代码质量检查
flake8>=6.1.0
pylint>=2.17.0

# 文档生成
sphinx>=7.2.0
```

### 6.3 依赖说明

| 依赖 | 版本 | 用途 | 优先级 |
|------|------|------|--------|
| **click** | 8.1+ | CLI 框架，命令解析 | P0 |
| **tabulate** | 0.9+ | 终端表格格式化 | P0 |
| **colorama** | 0.4+ | 跨平台彩色输出 | P1 |
| **validators** | 0.22+ | URL 格式验证 | P1 |
| **requests** | 2.31+ | HTTP 请求（自动获取标题） | P2 |
| **beautifulsoup4** | 4.12+ | HTML 解析（提取标题） | P2 |
| **lxml** | 4.9+ | XML/HTML 解析器 | P2 |
| **pytest** | 7.4+ | 单元测试框架 | Dev |
| **black** | 23.9+ | 代码格式化 | Dev |
| **mypy** | 1.5+ | 静态类型检查 | Dev |

### 6.4 安装配置（setup.py）

```python
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="bookmark-manager",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A command-line bookmark manager",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/bookmark-manager",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "bookmark=bookmarks.cli.main:cli",
        ],
    },
)
```

---

## 7. 开发规范

### 7.1 代码规范

- **格式化**: 使用 Black（行长度 88）
- **导入排序**: 使用 isort
- **类型提示**: 所有公共函数使用类型提示
- **文档字符串**: 使用 Google 风格 docstring

### 7.2 测试规范

- **单元测试覆盖率**: >= 80%
- **测试命名**: `test_<function_name>_<scenario>`
- **Fixtures**: 共享测试数据放在 `conftest.py`

### 7.3 Git 规范

**提交信息格式**:
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type 类型**:
- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建/工具链

**示例**:
```
feat(cli): add bookmark list command

Implement the list command with tag filtering and sorting options.

Closes #12
```

### 7.4 版本规范

遵循语义化版本（SemVer）:
- **MAJOR**: 不兼容的 API 变更
- **MINOR**: 向后兼容的功能新增
- **PATCH**: 向后兼容的 Bug 修复

---

## 附录

### A. 技术决策记录

#### ADR-001: 选择 JSON 作为 MVP 存储方案

**Context**: 需要选择数据持久化方案

**Decision**: MVP 使用 JSON，v2.0 迁移到 SQLite

**Consequences**:
- ✅ 开发速度快
- ✅ 易于调试
- ❌ 大数据量性能差
- ⚠️ 需要设计存储抽象层便于迁移

#### ADR-002: 选择 Click 作为 CLI 框架

**Context**: 需要选择 CLI 框架

**Decision**: 使用 Click 而非 argparse

**Consequences**:
- ✅ API 更简洁
- ✅ 自动帮助生成
- ✅ 插件生态丰富
- ❌ 增加外部依赖

### B. 性能优化建议

1. **搜索优化**:
   - 建立倒排索引（标签 → 书签 ID）
   - 缓存搜索结果

2. **存储优化**:
   - 增量写入（只保存变更）
   - 压缩备份文件

3. **启动优化**:
   - 延迟加载数据（只在需要时读取）
   - 缓存配置文件

### C. 安全考虑

1. **数据验证**: 所有用户输入进行验证
2. **路径遍历**: 防止路径遍历攻击（`../` 等）
3. **命令注入**: 不执行用户提供的 shell 命令
4. **文件权限**: 数据文件设置合理权限（600）

---

**文档修订历史**:
- v1.0 (2026-03-24): 初始版本
