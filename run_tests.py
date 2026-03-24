#!/usr/bin/env python3
"""
测试运行脚本 - Python 版本
"""

import sys
import subprocess
from pathlib import Path


def run_command(cmd, description):
    """运行命令并返回结果"""
    print(f"\n{'='*60}")
    print(f"  {description}")
    print(f"{'='*60}\n")

    result = subprocess.run(cmd, shell=True)
    return result.returncode == 0


def main():
    print("="*60)
    print("  书签管理器 - 测试套件 (Python 版本)")
    print("="*60)

    # 切换到项目目录
    project_dir = Path(__file__).parent
    import os
    os.chdir(project_dir)

    results = {}

    # 1. 运行单元测试
    results['unit'] = run_command(
        "pytest tests/test_models.py tests/test_storage.py tests/test_utils.py "
        "tests/test_validators.py tests/test_search.py tests/test_manager.py -v",
        "运行单元测试"
    )

    # 2. 运行集成测试
    results['integration'] = run_command(
        "pytest tests/test_cli.py -v",
        "运行集成测试"
    )

    # 3. 生成覆盖率报告
    results['coverage'] = run_command(
        "pytest tests/ --cov=bookmarks --cov-report=term --cov-report=html",
        "生成覆盖率报告"
    )

    # 总结
    print("\n" + "="*60)
    print("  测试总结")
    print("="*60 + "\n")

    status_symbol = {True: "✓", False: "✗"}
    status_color = {True: "\033[92m", False: "\033[91m"}
    reset = "\033[0m"

    for name, passed in results.items():
        symbol = status_symbol[passed]
        color = status_color[passed]
        status = "通过" if passed else "失败"
        print(f"{color}{symbol} {name.capitalize()}: {status}{reset}")

    print()

    if all(results.values()):
        print("\033[92m" + "="*60)
        print("  所有测试通过! ✓")
        print("="*60 + "\033[0m")
        return 0
    else:
        print("\033[91m" + "="*60)
        print("  部分测试失败! ✗")
        print("="*60 + "\033[0m")
        return 1


if __name__ == '__main__':
    sys.exit(main())
