# 贡献指南

感谢你考虑为 Bookmark Manager 做贡献！

## 行为准则

本项目遵循贡献者公约（Contributor Covenant）。参与本项目即表示你同意遵守其条款。

## 如何贡献

### 报告 Bug

如果你发现了 bug，请：

1. **检查是否已存在** - 搜索 [Issues](https://github.com/yourusername/bookmark-manager/issues) 查看是否已有人报告
2. **创建新 Issue** - 如果没有找到，创建新 Issue 并包含：
   - 清晰的标题和描述
   - 重现步骤
   - 预期行为和实际行为
   - 环境信息（Python 版本、操作系统等）
   - 错误信息和日志

**Issue 模板：**

```markdown
## Bug 描述
简要描述问题

## 重现步骤
1. 执行命令 `bookmark add ...`
2. 查看输出
3. 出现错误

## 预期行为
应该显示...

## 实际行为
实际显示...

## 环境信息
- Python 版本: 3.10
- OS: Ubuntu 22.04
- Bookmark Manager 版本: 1.0.0

## 错误信息
```
错误日志...
```
```

### 提出新功能

如果你有新功能建议，请：

1. **创建 Feature Request Issue**
2. **描述使用场景** - 为什么需要这个功能？
3. **提供实现思路** - 如果有想法的话（可选）
4. **等待讨论** - 维护者会评估可行性

**Feature Request 模板：**

```markdown
## 功能描述
简要描述建议的功能

## 使用场景
为什么需要这个功能？解决什么问题？

## 实现思路（可选）
如何实现这个功能？

## 替代方案（可选）
是否有其他解决方案？
```

### 提交代码

#### 开发流程

1. **Fork 仓库**

   点击右上角的 Fork 按钮

2. **克隆到本地**

   ```bash
   git clone https://github.com/yourusername/bookmark-manager.git
   cd bookmark-manager
   ```

3. **创建开发分支**

   ```bash
   git checkout -b feature/amazing-feature
   # 或
   git checkout -b fix/bug-description
   ```

4. **设置开发环境**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements-dev.txt
   pip install -e .
   ```

5. **编写代码**

   - 遵循项目代码风格
   - 添加必要的注释和文档字符串
   - 保持代码简洁和可读

6. **编写测试**

   ```bash
   # 为新功能添加测试
   # 在 tests/ 目录下创建或修改测试文件
   
   # 运行测试
   pytest tests/ -v
   
   # 检查覆盖率
   pytest --cov=bookmarks --cov-report=term-missing
   ```

7. **代码质量检查**

   ```bash
   # 格式化代码
   black bookmarks/ tests/
   isort bookmarks/ tests/
   
   # 代码检查
   flake8 bookmarks/ tests/ --max-line-length=100
   mypy bookmarks/ --ignore-missing-imports
   
   # 或使用 make
   make format
   make lint
   ```

8. **提交代码**

   ```bash
   git add .
   git commit -m "feat: add amazing feature"
   ```

   **提交信息规范（Conventional Commits）：**
   
   ```
   <type>: <description>
   
   [optional body]
   
   [optional footer]
   ```
   
   类型（type）：
   - `feat`: 新功能
   - `fix`: Bug 修复
   - `docs`: 文档更新
   - `style`: 代码格式（不影响功能）
   - `refactor`: 重构
   - `test`: 测试相关
   - `chore`: 构建/工具相关
   
   示例：
   ```
   feat: add SQLite storage backend
   
   - Implement SQLiteStorage class
   - Add migration from JSON
   - Update CLI to support backend selection
   
   Closes #123
   ```

9. **推送到你的 Fork**

   ```bash
   git push origin feature/amazing-feature
   ```

10. **创建 Pull Request**

    - 访问你的 Fork 页面
    - 点击 "New Pull Request"
    - 填写 PR 描述
    - 等待 Review

#### Pull Request 规范

**PR 标题格式：**
```
<type>: <short description>
```

**PR 描述模板：**
```markdown
## 变更说明
简要描述这个 PR 做了什么

## 关联 Issue
Closes #123

## 变更类型
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## 测试
- [ ] 所有现有测试通过
- [ ] 添加了新测试
- [ ] 测试覆盖率未降低

## Checklist
- [ ] 代码已格式化（black + isort）
- [ ] 通过了 lint 检查（flake8 + mypy）
- [ ] 更新了文档（如需要）
- [ ] 更新了 CHANGELOG.md（如需要）
```

## 代码规范

### Python 风格

- 遵循 [PEP 8](https://pep8.org/)
- 使用 **Black** 格式化（行长度 100）
- 使用 **isort** 排序导入
- 添加**类型注解**（Type Hints）

### 文档字符串

使用 Google 风格的 docstrings：

```python
def add_bookmark(url: str, title: str, tags: List[str]) -> Bookmark:
    """
    添加一个新书签
    
    Args:
        url: 书签 URL
        title: 书签标题
        tags: 标签列表
        
    Returns:
        Bookmark: 创建的书签对象
        
    Raises:
        ValueError: URL 无效时
    """
    pass
```

### 测试规范

- 每个新功能必须有测试
- 测试文件命名：`test_<module>.py`
- 测试类命名：`Test<ClassName>`
- 测试方法命名：`test_<description>`
- 保持测试覆盖率 ≥ 85%

示例：

```python
class TestBookmarkManager:
    def test_add_bookmark(self, manager):
        """测试添加书签"""
        bookmark = manager.add_bookmark(
            url="https://example.com",
            title="Example"
        )
        assert bookmark.url == "https://example.com"
        assert bookmark.title == "Example"
```

### 提交规范

**好的提交：**
```
feat: add bookmark export to HTML format

- Implement HTMLExporter class
- Add export command option -f html
- Update documentation
```

**不好的提交：**
```
update code
```

## 开发技巧

### 调试

```bash
# 使用 Python debugger
import pdb; pdb.set_trace()

# 或使用 ipython
import IPython; IPython.embed()
```

### 运行单个测试

```bash
# 运行单个测试文件
pytest tests/test_models.py -v

# 运行单个测试用例
pytest tests/test_models.py::TestBookmark::test_create_bookmark -v

# 带调试输出
pytest tests/test_models.py -v -s
```

### 查看覆盖率详情

```bash
pytest --cov=bookmarks --cov-report=html
firefox htmlcov/index.html
```

## Review 流程

1. **自动检查** - CI 会自动运行测试和 lint
2. **代码审查** - 维护者会审查代码
3. **讨论修改** - 可能会要求修改
4. **合并** - 审查通过后会合并

## 获取帮助

- 创建 [Discussion](https://github.com/yourusername/bookmark-manager/discussions)
- 加入社区聊天（如果有）
- 阅读 [README.md](README.md) 和文档

## 许可证

提交代码即表示你同意以 MIT License 授权你的贡献。

---

再次感谢你的贡献！🎉
