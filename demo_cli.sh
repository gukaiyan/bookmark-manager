#!/bin/bash
# CLI 功能演示脚本

set -e

echo "========================================"
echo "  书签管理器 CLI 功能演示"
echo "========================================"
echo

# 使用临时数据文件
export BOOKMARK_DATA_FILE="/tmp/demo_bookmarks.json"
rm -f "$BOOKMARK_DATA_FILE"

echo "数据文件: $BOOKMARK_DATA_FILE"
echo

# 1. 添加书签
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "1. 添加书签"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

bookmark add "https://docs.python.org/3/" -t "Python 3 Documentation" -T "python,docs,programming"
echo
bookmark add "https://flask.palletsprojects.com/" -t "Flask Web Framework" -T "python,web,flask"
echo
bookmark add "https://github.com/" -t "GitHub" -T "tools,dev,git"
echo
bookmark add "https://www.python.org/" -t "Python Homepage" -T "python"
echo

# 2. 列出所有书签
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "2. 列出所有书签"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

bookmark list
echo

# 3. 搜索书签
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "3. 搜索书签"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

bookmark search "python"
echo

# 4. 按标签筛选
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "4. 按标签筛选"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

bookmark list -T python
echo

# 5. 查看详情
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "5. 查看书签详情"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

# 获取第一个书签的 ID
FIRST_ID=$(bookmark list | grep -oP '^\S+' | head -1)
bookmark show "$FIRST_ID"
echo

# 6. 编辑书签
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "6. 编辑书签"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

bookmark edit "$FIRST_ID" --add-tags "favorite,reference"
echo

# 7. 列出所有标签
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "7. 列出所有标签"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

bookmark tags
echo

# 8. 统计信息
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "8. 统计信息"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

bookmark stats
echo

# 9. 导出为 Markdown
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "9. 导出为 Markdown"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

bookmark export -o /tmp/demo_bookmarks.md
echo

echo "生成的 Markdown 文件:"
cat /tmp/demo_bookmarks.md | head -30
echo

# 10. 删除书签
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "10. 删除书签 (使用 --force 跳过确认)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

LAST_ID=$(bookmark list | grep -oP '^\S+' | tail -1)
bookmark delete "$LAST_ID" --force
echo

# 11. 最终列表
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "11. 最终书签列表"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo

bookmark list
echo

echo "========================================"
echo "  演示完成！"
echo "========================================"
echo
echo "提示: 查看更多命令帮助"
echo "  bookmark --help"
echo "  bookmark add --help"
echo
