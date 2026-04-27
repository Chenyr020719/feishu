#!/bin/bash

# 快速启动脚本

echo "=========================================="
echo "Auto-Fix Agent 快速启动"
echo "=========================================="

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python3"
    exit 1
fi

echo "✓ Python3 已安装"

# 检查依赖
if [ ! -d "venv" ]; then
    echo ""
    echo "创建虚拟环境..."
    python3 -m venv venv
    echo "✓ 虚拟环境已创建"
fi

echo ""
echo "激活虚拟环境..."
source venv/bin/activate

echo ""
echo "安装依赖..."
pip install -q -r requirements.txt
echo "✓ 依赖已安装"

# 检查配置
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  警告: 未找到 .env 文件"
    echo "请复制 .env.example 为 .env 并填写配置:"
    echo "  cp .env.example .env"
    echo "  # 编辑 .env 文件"
    exit 1
fi

echo "✓ 配置文件已存在"

# 初始化 Git
if [ ! -d "demo_service/.git" ]; then
    echo ""
    echo "初始化 Git 仓库..."
    cd demo_service
    git init
    git add .
    git commit -m "Initial commit with bugs"
    cd ..
    echo "✓ Git 仓库已初始化"
fi

echo ""
echo "=========================================="
echo "准备完成！"
echo "=========================================="
echo ""
echo "接下来的步骤:"
echo ""
echo "1. 启动 Web 服务 (终端 1):"
echo "   python demo_service/app.py"
echo ""
echo "2. 启动 Agent (终端 2):"
echo "   python main.py"
echo ""
echo "3. 触发错误 (终端 3):"
echo "   python trigger_errors.py divide"
echo ""
echo "或者使用演示脚本自动运行:"
echo "   ./demo.sh"
echo ""
