#!/bin/bash

# Git 仓库初始化脚本

echo "=================================="
echo "初始化 Git 仓库"
echo "=================================="

# 进入 demo_service 目录
cd demo_service

# 检查是否已经是 Git 仓库
if [ -d ".git" ]; then
    echo "✓ Git 仓库已存在"
else
    echo "正在初始化 Git 仓库..."
    git init
    echo "✓ Git 仓库初始化完成"
fi

# 配置 Git 用户信息
echo ""
echo "配置 Git 用户信息..."
git config user.name "Auto-Fix-Agent"
git config user.email "agent@autofix.local"
echo "✓ Git 用户信息配置完成"

# 创建 .gitignore
echo ""
echo "创建 .gitignore..."
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
*.egg-info/
dist/
build/

# Virtual Environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Logs
*.log
logs/

# Backup files
*.backup

# OS
.DS_Store
Thumbs.db

# Environment
.env
EOF
echo "✓ .gitignore 创建完成"

# 添加所有文件
echo ""
echo "添加文件到 Git..."
git add .
echo "✓ 文件添加完成"

# 创建初始提交
echo ""
echo "创建初始提交..."
git commit -m "Initial commit: Demo service with intentional bugs

- Flask web service with divide and process endpoints
- Intentional bugs for testing Auto-Fix-Agent
- Test suite included
"
echo "✓ 初始提交完成"

# 显示状态
echo ""
echo "=================================="
echo "Git 仓库设置完成！"
echo "=================================="
git log --oneline
echo ""
git status

echo ""
echo "提示："
echo "1. 当前在 main 分支"
echo "2. Agent 会自动创建 auto-fix/* 分支进行修复"
echo "3. 修复后需要人工审查并合并到 main 分支"
