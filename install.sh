#!/bin/bash
# Bookmark Manager 一键安装脚本

set -e

echo "=================================="
echo "  Bookmark Manager 安装向导"
echo "=================================="
echo

# 检查 Python 版本
check_python() {
    echo "检查 Python 版本..."
    if ! command -v python3 &> /dev/null; then
        echo "❌ 错误: 未找到 Python 3"
        echo "请先安装 Python 3.8 或更高版本"
        exit 1
    fi

    python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
    echo "✓ 找到 Python $python_version"

    # 检查版本是否 >= 3.8
    required_version="3.8"
    if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
        echo "❌ 错误: Python 版本过低（需要 >= 3.8）"
        exit 1
    fi
}

# 创建虚拟环境
create_venv() {
    echo
    echo "创建虚拟环境..."
    if [ -d "venv" ]; then
        echo "⚠ 虚拟环境已存在，跳过创建"
    else
        python3 -m venv venv
        echo "✓ 虚拟环境创建成功"
    fi
}

# 激活虚拟环境
activate_venv() {
    echo
    echo "激活虚拟环境..."
    source venv/bin/activate
    echo "✓ 虚拟环境已激活"
}

# 安装依赖
install_dependencies() {
    echo
    echo "安装依赖..."
    pip install --upgrade pip -q
    pip install -r requirements.txt -q
    echo "✓ 依赖安装成功"
}

# 安装包
install_package() {
    echo
    echo "安装 bookmark 命令..."
    pip install -e . -q
    echo "✓ 安装成功"
}

# 验证安装
verify_installation() {
    echo
    echo "验证安装..."
    if command -v bookmark &> /dev/null; then
        version=$(bookmark --version 2>&1)
        echo "✓ 安装验证成功: $version"
    else
        echo "❌ 验证失败: bookmark 命令不可用"
        exit 1
    fi
}

# 主函数
main() {
    check_python
    create_venv
    activate_venv
    install_dependencies
    install_package
    verify_installation

    echo
    echo "=================================="
    echo "  安装完成！"
    echo "=================================="
    echo
    echo "开始使用："
    echo "  1. 激活虚拟环境: source venv/bin/activate"
    echo "  2. 查看帮助: bookmark --help"
    echo "  3. 添加书签: bookmark add https://example.com"
    echo
    echo "文档: https://github.com/yourusername/bookmark-manager"
    echo
}

main
