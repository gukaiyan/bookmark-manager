# Changelog

本文档记录 Bookmark Manager 的所有重要变更。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
并遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

### 计划中
- 浏览器书签导入（Chrome、Firefox、Safari）
- 自动获取网页标题
- 配置文件支持
- HTML 导出格式

## [1.0.0] - 2026-03-24

### 新增
- ✅ 基本 CRUD 操作（添加、查看、编辑、删除）
- ✅ 智能搜索功能（多字段模糊搜索 + 相关性排序）
- ✅ 标签管理（多标签支持、自动规范化）
- ✅ Markdown 导出（支持按标签分组）
- ✅ 统计信息展示
- ✅ 短 ID 支持（8 位字符即可操作）
- ✅ 自动备份（保留最近 10 个）
- ✅ 原子写入（防止数据损坏）
- ✅ 彩色输出和表格展示
- ✅ 完整的 CLI 命令集（9 个命令）

### CLI 命令
- `bookmark add` - 添加书签
- `bookmark list` - 列出书签（支持筛选、排序、分页）
- `bookmark search` - 搜索书签
- `bookmark show` - 显示书签详情
- `bookmark edit` - 编辑书签
- `bookmark delete` - 删除书签
- `bookmark tags` - 列出标签
- `bookmark stats` - 统计信息
- `bookmark export` - 导出 Markdown

### 技术实现
- 三层架构设计（CLI → Service → Storage）
- 抽象存储接口（便于扩展）
- 使用 Click 框架构建 CLI
- 使用 pytest 进行测试（117 个测试用例）
- 代码覆盖率：87%

### 文档
- 完整的 README.md
- 产品需求文档（PRD.md）
- 技术设计文档（TECH-DESIGN.md）
- 完整的命令参考
- 开发指南

---

## 版本说明

### 版本号格式：MAJOR.MINOR.PATCH

- **MAJOR**: 不兼容的 API 变更
- **MINOR**: 向后兼容的功能新增
- **PATCH**: 向后兼容的问题修复

### 变更类型

- **新增** - 新功能
- **变更** - 现有功能的变化
- **废弃** - 即将移除的功能
- **移除** - 已移除的功能
- **修复** - Bug 修复
- **安全** - 安全相关的修复

---

[Unreleased]: https://github.com/yourusername/bookmark-manager/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/yourusername/bookmark-manager/releases/tag/v1.0.0
