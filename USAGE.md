# 使用指南

## 快速演示步骤

### 准备工作

1. **安装依赖**
```bash
pip install -r requirements.txt
```

2. **配置环境变量**
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API Key 和 Webhook URL
```

3. **初始化 Git**
```bash
cd demo_service
git init
git add .
git commit -m "Initial commit with bugs"
cd ..
```

### 演示流程

#### 终端 1: 启动 Web 服务

```bash
python demo_service/app.py
```

你会看到：
```
 * Running on http://0.0.0.0:5000
```

#### 终端 2: 启动 Agent

```bash
python main.py
```

你会看到：
```
============================================================
Auto-Fix Agent 启动
============================================================
监控日志: ./logs/service.log
检查间隔: 10 秒
最大修复尝试: 3 次
============================================================
开始监控日志文件: ./logs/service.log
```

#### 终端 3: 触发错误

```bash
# 触发除零错误
python trigger_errors.py divide
```

### 观察 Agent 工作

在终端 2 中，你会看到 Agent 的工作流程：

```
============================================================
检测到错误!
============================================================
错误类型: ZeroDivisionError
错误消息: division by zero
文件: demo_service/app.py
行号: 42

开始自动修复 (尝试 1/3)...

[1/6] 读取代码文件...
✓ 已读取 app.py (95 行)

[2/6] 分析错误并生成修复方案...
✓ 已生成修复方案

[3/6] 应用修复...
✓ 修改了 app.py

[4/6] 运行测试...
✓ 测试通过

[5/6] 提交修复...
✓ 已提交到分支 auto-fix/1714200000

[6/6] 发送飞书通知...
✓ 已发送飞书通知

✅ 修复成功!
分支: auto-fix/1714200000
提交: abc123def
```

### 查看修复结果

1. **查看 Git 分支**
```bash
cd demo_service
git branch
# 你会看到新创建的 auto-fix/* 分支
```

2. **查看代码变更**
```bash
git diff main auto-fix/1714200000
```

3. **查看飞书通知**
打开飞书，你会收到一张卡片通知，包含：
- 错误信息
- 修复描述
- 分支名称
- 测试状态
- 查看代码变更的链接

## 测试其他错误

### 类型错误

```bash
python trigger_errors.py type
```

### None 值错误

```bash
python trigger_errors.py none
```

### 触发所有错误

```bash
python trigger_errors.py
```

## 手动测试 API

### 健康检查

```bash
curl http://localhost:5000/health
```

### 触发除零错误

```bash
curl -X POST http://localhost:5000/api/divide \
  -H "Content-Type: application/json" \
  -d '{"x": 10, "y": 0}'
```

### 触发类型错误

```bash
curl http://localhost:5000/api/user/123
```

### 触发 None 错误

```bash
curl -X POST http://localhost:5000/api/process \
  -H "Content-Type: application/json" \
  -d '{}'
```

## 查看日志

```bash
tail -f logs/service.log
```

## 停止服务

- 在各个终端按 `Ctrl+C` 停止服务

## 重置演示环境

```bash
# 删除日志
rm -rf logs/*.log

# 重置 Git（可选）
cd demo_service
git checkout main
git branch -D auto-fix/*
cd ..
```

## 常见问题

### Q: Agent 没有检测到错误？

A: 检查以下几点：
1. 日志文件路径是否正确
2. 服务是否正在运行
3. 是否成功触发了错误

### Q: 修复失败？

A: 可能的原因：
1. Claude API Key 未配置或无效
2. 代码太复杂，LLM 无法理解
3. 测试失败（但仍会提交，需要人工审查）

### Q: 飞书通知没收到？

A: 检查：
1. Webhook URL 是否正确
2. 机器人是否在群聊中
3. 网络连接是否正常

### Q: Git 提交失败？

A: 确保：
1. demo_service 目录已初始化为 Git 仓库
2. 有写入权限
3. Git 配置正确

## 高级用法

### 使用 watchdog 监控

```bash
python main.py --watchdog
```

### 自定义配置

编辑 `config.py` 或设置环境变量：

```bash
export AGENT_CHECK_INTERVAL=5
export AGENT_MAX_FIX_ATTEMPTS=5
python main.py
```

### 只测试飞书通知

```bash
python notifications/feishu.py
```

## 录制演示视频建议

1. **准备阶段** (30秒)
   - 展示项目结构
   - 展示配置文件

2. **启动服务** (30秒)
   - 启动 Web 服务
   - 启动 Agent
   - 展示监控状态

3. **触发错误** (1分钟)
   - 运行 trigger_errors.py
   - 展示服务日志中的错误

4. **Agent 工作** (2分钟)
   - 展示 Agent 检测到错误
   - 展示分析和修复过程
   - 展示测试通过
   - 展示 Git 提交

5. **查看结果** (1分钟)
   - 展示飞书通知
   - 展示代码变更
   - 展示 Git 历史

6. **验证修复** (30秒)
   - 切换到修复分支
   - 重新触发相同错误
   - 展示错误已修复

总时长: 约 5-6 分钟
