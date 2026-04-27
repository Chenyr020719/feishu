#!/bin/bash

# 自动演示脚本

echo "=========================================="
echo "Auto-Fix Agent 自动演示"
echo "=========================================="
echo ""
echo "此脚本将自动演示完整的修复流程"
echo ""

# 检查配置
if [ ! -f ".env" ]; then
    echo "❌ 错误: 未找到 .env 文件"
    echo "请先运行: ./setup.sh"
    exit 1
fi

# 创建日志目录
mkdir -p logs

echo "步骤 1: 启动 Web 服务..."
python demo_service/app.py > /dev/null 2>&1 &
SERVICE_PID=$!
echo "✓ Web 服务已启动 (PID: $SERVICE_PID)"
sleep 3

echo ""
echo "步骤 2: 启动 Agent..."
python main.py > agent.log 2>&1 &
AGENT_PID=$!
echo "✓ Agent 已启动 (PID: $AGENT_PID)"
sleep 3

echo ""
echo "步骤 3: 触发除零错误..."
python trigger_errors.py divide
sleep 2

echo ""
echo "步骤 4: 等待 Agent 检测并修复..."
echo "(查看 agent.log 了解详细过程)"
echo ""

# 等待一段时间让 Agent 工作
for i in {1..30}; do
    echo -n "."
    sleep 1

    # 检查是否有新的 Git 分支
    cd demo_service
    NEW_BRANCH=$(git branch | grep "auto-fix" | head -1)
    cd ..

    if [ ! -z "$NEW_BRANCH" ]; then
        echo ""
        echo ""
        echo "✅ 检测到修复完成!"
        echo "新分支: $NEW_BRANCH"
        break
    fi
done

echo ""
echo ""
echo "=========================================="
echo "演示结果"
echo "=========================================="

# 显示 Git 分支
echo ""
echo "Git 分支:"
cd demo_service
git branch
cd ..

# 显示最后几行 Agent 日志
echo ""
echo "Agent 日志 (最后 20 行):"
tail -20 agent.log

echo ""
echo "=========================================="
echo "清理"
echo "=========================================="
echo ""
echo "停止服务..."
kill $SERVICE_PID 2>/dev/null
kill $AGENT_PID 2>/dev/null
echo "✓ 服务已停止"

echo ""
echo "查看完整日志:"
echo "  cat agent.log"
echo "  cat logs/service.log"
echo ""
echo "查看代码变更:"
echo "  cd demo_service"
echo "  git diff main auto-fix/*"
echo ""
