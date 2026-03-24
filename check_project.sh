#!/bin/bash
# 项目健康检查脚本

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "=================================="
echo "  Bookmark Manager - 项目检查"
echo "=================================="
echo

# 检查项目结构
check_structure() {
    echo "1. 检查项目结构..."
    
    required_dirs=(
        "bookmarks"
        "bookmarks/cli"
        "bookmarks/core"
        "bookmarks/storage"
        "bookmarks/models"
        "bookmarks/exporters"
        "bookmarks/utils"
        "tests"
        "docs"
    )
    
    for dir in "${required_dirs[@]}"; do
        if [ -d "$dir" ]; then
            echo -e "  ${GREEN}✓${NC} $dir"
        else
            echo -e "  ${RED}✗${NC} $dir (缺失)"
            exit 1
        fi
    done
}

# 检查必需文件
check_files() {
    echo
    echo "2. 检查必需文件..."
    
    required_files=(
        "README.md"
        "LICENSE"
        "setup.py"
        "requirements.txt"
        "requirements-dev.txt"
        "pyproject.toml"
        "Makefile"
        ".gitignore"
        "CONTRIBUTING.md"
        "docs/CHANGELOG.md"
    )
    
    for file in "${required_files[@]}"; do
        if [ -f "$file" ]; then
            echo -e "  ${GREEN}✓${NC} $file"
        else
            echo -e "  ${YELLOW}⚠${NC} $file (建议添加)"
        fi
    done
}

# 检查虚拟环境
check_venv() {
    echo
    echo "3. 检查虚拟环境..."
    
    if [ -d "venv" ]; then
        echo -e "  ${GREEN}✓${NC} 虚拟环境存在"
        
        if [ -f "venv/bin/python" ]; then
            python_version=$(venv/bin/python --version)
            echo -e "  ${GREEN}✓${NC} Python: $python_version"
        fi
    else
        echo -e "  ${YELLOW}⚠${NC} 虚拟环境不存在"
        echo "    运行: python3 -m venv venv"
    fi
}

# 检查依赖
check_dependencies() {
    echo
    echo "4. 检查依赖..."
    
    if [ ! -d "venv" ]; then
        echo -e "  ${YELLOW}⚠${NC} 跳过（虚拟环境不存在）"
        return
    fi
    
    source venv/bin/activate
    
    required_packages=(
        "click"
        "tabulate"
        "colorama"
        "validators"
        "pytest"
    )
    
    for pkg in "${required_packages[@]}"; do
        if python -c "import $pkg" 2>/dev/null; then
            version=$(python -c "import $pkg; print($pkg.__version__)" 2>/dev/null || echo "unknown")
            echo -e "  ${GREEN}✓${NC} $pkg ($version)"
        else
            echo -e "  ${RED}✗${NC} $pkg (未安装)"
        fi
    done
}

# 运行测试
check_tests() {
    echo
    echo "5. 运行测试..."
    
    if [ ! -d "venv" ]; then
        echo -e "  ${YELLOW}⚠${NC} 跳过（虚拟环境不存在）"
        return
    fi
    
    source venv/bin/activate
    
    if pytest tests/ -q --tb=no 2>/dev/null; then
        test_count=$(pytest tests/ --collect-only -q 2>/dev/null | tail -1)
        echo -e "  ${GREEN}✓${NC} 所有测试通过 ($test_count)"
    else
        echo -e "  ${RED}✗${NC} 部分测试失败"
    fi
}

# 检查代码质量
check_quality() {
    echo
    echo "6. 检查代码质量..."
    
    if [ ! -d "venv" ]; then
        echo -e "  ${YELLOW}⚠${NC} 跳过（虚拟环境不存在）"
        return
    fi
    
    source venv/bin/activate
    
    # 检查格式
    if command -v black &> /dev/null; then
        if black bookmarks/ tests/ --check -q 2>/dev/null; then
            echo -e "  ${GREEN}✓${NC} Black 格式检查通过"
        else
            echo -e "  ${YELLOW}⚠${NC} 需要格式化（运行: black bookmarks/ tests/）"
        fi
    fi
}

# 检查命令可用性
check_command() {
    echo
    echo "7. 检查命令..."
    
    if [ ! -d "venv" ]; then
        echo -e "  ${YELLOW}⚠${NC} 跳过（虚拟环境不存在）"
        return
    fi
    
    source venv/bin/activate
    
    if command -v bookmark &> /dev/null; then
        version=$(bookmark --version 2>&1)
        echo -e "  ${GREEN}✓${NC} bookmark 命令可用: $version"
    else
        echo -e "  ${RED}✗${NC} bookmark 命令不可用"
        echo "    运行: pip install -e ."
    fi
}

# 总结
summary() {
    echo
    echo "=================================="
    echo "  检查完成！"
    echo "=================================="
    echo
    echo "下一步："
    echo "  1. 激活虚拟环境: source venv/bin/activate"
    echo "  2. 运行测试: pytest tests/"
    echo "  3. 查看帮助: bookmark --help"
    echo
}

# 主函数
main() {
    check_structure
    check_files
    check_venv
    check_dependencies
    check_tests
    check_quality
    check_command
    summary
}

main
