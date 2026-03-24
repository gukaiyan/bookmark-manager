#!/bin/bash
# 测试运行脚本 - 运行所有测试并生成覆盖率报告

set -e

echo "======================================"
echo "  书签管理器 - 测试套件"
echo "======================================"
echo

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo -e "${RED}✗ 虚拟环境不存在${NC}"
    echo "请先运行: python3 -m venv venv && source venv/bin/activate && pip install -r requirements-dev.txt"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate

# 检查依赖
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}1. 检查依赖${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo

if ! python -c "import pytest" 2>/dev/null; then
    echo -e "${YELLOW}⚠ pytest 未安装，正在安装...${NC}"
    pip install -q pytest pytest-cov
fi

echo -e "${GREEN}✓ 所有依赖已就绪${NC}"
echo

# 运行单元测试
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}2. 运行单元测试${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo

echo -e "${YELLOW}测试模块:${NC}"
echo "  • test_models.py - 数据模型测试"
echo "  • test_storage.py - 存储层测试"
echo "  • test_utils.py - 工具函数测试"
echo "  • test_validators.py - 验证器测试"
echo "  • test_search.py - 搜索引擎测试"
echo "  • test_manager.py - 管理器测试"
echo

pytest tests/test_models.py tests/test_storage.py tests/test_utils.py \
       tests/test_validators.py tests/test_search.py tests/test_manager.py \
       -v --tb=short

UNIT_TEST_EXIT=$?
echo

# 运行集成测试
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}3. 运行集成测试${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo

echo -e "${YELLOW}测试模块:${NC}"
echo "  • test_cli.py - CLI 集成测试"
echo

pytest tests/test_cli.py -v --tb=short

CLI_TEST_EXIT=$?
echo

# 运行所有测试并生成覆盖率报告
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}4. 生成覆盖率报告${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo

pytest tests/ \
    --cov=bookmarks \
    --cov-report=term-missing \
    --cov-report=html \
    -v

COV_EXIT=$?
echo

# 总结
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}5. 测试总结${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo

if [ $UNIT_TEST_EXIT -eq 0 ]; then
    echo -e "${GREEN}✓ 单元测试: 通过${NC}"
else
    echo -e "${RED}✗ 单元测试: 失败${NC}"
fi

if [ $CLI_TEST_EXIT -eq 0 ]; then
    echo -e "${GREEN}✓ 集成测试: 通过${NC}"
else
    echo -e "${RED}✗ 集成测试: 失败${NC}"
fi

if [ $COV_EXIT -eq 0 ]; then
    echo -e "${GREEN}✓ 覆盖率报告: 已生成${NC}"
    echo -e "${YELLOW}  HTML 报告: htmlcov/index.html${NC}"
else
    echo -e "${RED}✗ 覆盖率报告: 生成失败${NC}"
fi

echo

# 计算总测试数
TOTAL_TESTS=$(pytest tests/ --collect-only -q | tail -1 | awk '{print $1}')
echo -e "${BLUE}总测试数: ${TOTAL_TESTS}${NC}"

# 检查覆盖率
if [ -f ".coverage" ]; then
    COVERAGE=$(python -c "
import coverage
cov = coverage.Coverage()
cov.load()
total = cov.report(show_missing=False)
print(f'{total:.1f}')
" 2>/dev/null || echo "N/A")
    echo -e "${BLUE}代码覆盖率: ${COVERAGE}%${NC}"
fi

echo

# 退出码
if [ $UNIT_TEST_EXIT -eq 0 ] && [ $CLI_TEST_EXIT -eq 0 ]; then
    echo -e "${GREEN}======================================"
    echo -e "  所有测试通过! ✓"
    echo -e "======================================${NC}"
    exit 0
else
    echo -e "${RED}======================================"
    echo -e "  部分测试失败! ✗"
    echo -e "======================================${NC}"
    exit 1
fi
