#!/bin/bash
# 简化的 CLI 测试脚本

export BOOKMARK_DATA_FILE="/tmp/cli_test.json"
rm -f "$BOOKMARK_DATA_FILE"

echo "=== 测试 bookmark add ==="
bookmark add "https://example.com" -t "Example" -T "test,demo"
echo

echo "=== 测试 bookmark list ==="
bookmark list
echo

echo "=== 测试 bookmark search ==="
bookmark search "example"
echo

echo "=== 测试 bookmark tags ==="
bookmark tags
echo

echo "=== 测试 bookmark stats ==="
bookmark stats
echo

echo "=== 测试 bookmark export ==="
bookmark export -o /tmp/test_export.md
cat /tmp/test_export.md
echo

echo "所有测试完成！"
