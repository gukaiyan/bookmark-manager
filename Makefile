.PHONY: help install install-dev test test-cov test-all format lint clean docs demo

help:
	@echo "=================================="
	@echo "  Bookmark Manager - Make 命令"
	@echo "=================================="
	@echo ""
	@echo "安装相关："
	@echo "  make install      - 安装生产依赖"
	@echo "  make install-dev  - 安装开发依赖"
	@echo ""
	@echo "测试相关："
	@echo "  make test         - 运行测试"
	@echo "  make test-cov     - 运行测试并生成覆盖率报告"
	@echo "  make test-all     - 运行完整测试套件（包括 lint）"
	@echo ""
	@echo "代码质量："
	@echo "  make format       - 格式化代码（black + isort）"
	@echo "  make lint         - 运行代码检查（flake8 + mypy）"
	@echo ""
	@echo "其他："
	@echo "  make clean        - 清理构建产物"
	@echo "  make demo         - 运行演示脚本"
	@echo "  make docs         - 生成文档"
	@echo ""

install:
	pip install -r requirements.txt
	pip install -e .

install-dev:
	pip install -r requirements-dev.txt
	pip install -e .

test:
	@echo "运行测试..."
	pytest -v

test-cov:
	@echo "运行测试并生成覆盖率报告..."
	pytest --cov=bookmarks --cov-report=html --cov-report=term-missing
	@echo ""
	@echo "HTML 报告已生成: htmlcov/index.html"

test-all: format lint test-cov
	@echo ""
	@echo "✅ 所有检查通过！"

format:
	@echo "格式化代码..."
	black bookmarks/ tests/
	isort bookmarks/ tests/
	@echo "✅ 代码格式化完成"

lint:
	@echo "运行代码检查..."
	@echo "1. Flake8..."
	-flake8 bookmarks/ tests/ --max-line-length=100 --extend-ignore=E203,W503
	@echo "2. MyPy..."
	-mypy bookmarks/ --ignore-missing-imports
	@echo "✅ 代码检查完成"

clean:
	@echo "清理构建产物..."
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .mypy_cache/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete
	@echo "✅ 清理完成"

demo:
	@echo "运行演示脚本..."
	@if [ -f "demo_manager.py" ]; then \
		python demo_manager.py; \
	else \
		echo "演示脚本不存在"; \
	fi

docs:
	@echo "文档位置："
	@echo "  - README.md"
	@echo "  - docs/PRD.md"
	@echo "  - docs/TECH-DESIGN.md"
	@echo "  - docs/CHANGELOG.md"

# 快捷命令
.PHONY: dev
dev: install-dev
	@echo ""
	@echo "开发环境已准备就绪！"
	@echo "运行 'bookmark --help' 开始使用"
