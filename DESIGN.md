# 实现方案文档

## 项目概述

本项目实现了一个基于 Agent 的服务自动化修复系统，能够：
1. 监控 Web 服务的运行状态
2. 自动检测错误和异常
3. 使用大模型分析问题根因
4. 自动生成并应用修复方案
5. 运行测试验证修复
6. 提交代码到 Git
7. 通过飞书通知开发者

## 技术架构

### 1. 系统分层

```
┌─────────────────────────────────────────┐
│         应用层 (Application)            │
│  - main.py (入口)                       │
│  - trigger_errors.py (测试工具)         │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│         业务层 (Business Logic)         │
│  - agent/core.py (核心逻辑)             │
│  - agent/llm.py (LLM 集成)              │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│         工具层 (Tool Layer)             │
│  - agent/tools.py (工具执行器)          │
│  - agent/monitor.py (日志监控)          │
│  - notifications/feishu.py (通知)       │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│         基础设施层 (Infrastructure)      │
│  - Flask (Web 服务)                     │
│  - Git (版本控制)                       │
│  - File System (日志存储)               │
└─────────────────────────────────────────┘
```

### 2. 核心组件

#### 2.1 Agent Core (agent/core.py)

**职责**:
- 协调整个修复流程
- 处理日志更新事件
- 管理修复尝试次数
- 调用各个工具完成任务

**关键方法**:
- `handle_log_update()`: 处理新的日志内容
- `fix_error()`: 执行完整的修复流程
- `run()`: 启动 Agent 主循环

**工作流程**:
```python
1. 监听日志更新
2. 检测错误关键字
3. 解析 Traceback
4. 读取出错代码
5. 调用 LLM 分析
6. 应用修复
7. 运行测试
8. Git 提交
9. 发送通知
```

#### 2.2 LLM Analyzer (agent/llm.py)

**职责**:
- 与 Claude API 交互
- 分析错误原因
- 生成修复方案
- 生成提交信息和 PR 描述

**关键方法**:
- `analyze_and_fix()`: 分析错误并生成修复
- `generate_commit_message()`: 生成提交信息
- `generate_pr_description()`: 生成 PR 描述

**Prompt 设计**:
```python
System Prompt:
- 定义 Agent 角色
- 说明修复原则
- 强调安全性和最佳实践

User Message:
- 错误信息（类型、消息、位置）
- 完整 Traceback
- 当前代码内容
- 要求使用工具修复
```

#### 2.3 Tool Executor (agent/tools.py)

**职责**:
- 实现所有工具的具体逻辑
- 提供统一的工具接口
- 处理工具执行错误

**工具列表**:

| 工具 | 功能 | 输入 | 输出 |
|------|------|------|------|
| `read_log` | 读取日志 | lines (行数) | 日志内容 |
| `read_code` | 读取代码 | file_path, start_line, end_line | 代码内容 |
| `modify_code` | 修改代码 | file_path, new_content | 操作结果 |
| `run_test` | 运行测试 | test_path | 测试结果 |
| `git_commit` | Git 提交 | message, files, branch_name | 提交信息 |

**工具定义格式** (符合 Claude API 规范):
```python
{
    "name": "tool_name",
    "description": "工具描述",
    "input_schema": {
        "type": "object",
        "properties": {...},
        "required": [...]
    }
}
```

#### 2.4 Log Monitor (agent/monitor.py)

**职责**:
- 监控日志文件变化
- 检测错误关键字
- 触发修复流程

**实现方式**:

1. **Watchdog 方式** (实时监控):
```python
- 使用 watchdog 库
- 监听文件系统事件
- 实时响应日志变化
```

2. **轮询方式** (简单可靠):
```python
- 定期检查文件大小
- 读取新增内容
- 适合简单场景
```

**错误检测**:
```python
error_keywords = [
    'ERROR', 'Error', 'Exception',
    'Traceback', 'CRITICAL', 'FATAL'
]
```

#### 2.5 Feishu Notifier (notifications/feishu.py)

**职责**:
- 发送飞书卡片通知
- 格式化通知内容
- 处理发送错误

**卡片结构**:
```json
{
  "header": "标题 + 状态颜色",
  "elements": [
    "错误信息",
    "分隔线",
    "修复信息",
    "分隔线",
    "提示文本",
    "操作按钮"
  ]
}
```

### 3. 数据流

```
日志文件 (service.log)
    ↓
LogMonitor 检测到错误
    ↓
解析 Traceback
    ↓
{
  error_type: "ZeroDivisionError",
  error_message: "division by zero",
  file_path: "app.py",
  line_number: 42,
  full_traceback: "..."
}
    ↓
ToolExecutor.read_code()
    ↓
{
  file_path: "app.py",
  content: "...",
  total_lines: 95
}
    ↓
ClaudeAnalyzer.analyze_and_fix()
    ↓
Claude API Response (Tool Use)
    ↓
ToolExecutor.modify_code()
    ↓
ToolExecutor.run_test()
    ↓
ToolExecutor.git_commit()
    ↓
FeishuNotifier.send_fix_notification()
    ↓
飞书群聊收到通知
```

## 关键技术点

### 1. Traceback 解析

使用正则表达式解析 Python Traceback:

```python
# 匹配 Traceback 块
traceback_pattern = r'Traceback \(most recent call last\):(.*?)(?=\n\d{4}-\d{2}-\d{2}|\Z)'

# 匹配文件和行号
file_pattern = r'File "([^"]+)", line (\d+)'

# 匹配错误类型和消息
error_pattern = r'(\w+Error): (.+?)(?=\n|$)'
```

### 2. Claude API Tool Use

**定义工具**:
```python
tools = [
    {
        "name": "modify_code",
        "description": "修改代码文件内容",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
                "new_content": {"type": "string"}
            },
            "required": ["file_path", "new_content"]
        }
    }
]
```

**调用 API**:
```python
response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=4096,
    system=system_prompt,
    tools=tools,
    messages=[{"role": "user", "content": user_message}]
)
```

**处理响应**:
```python
for content_block in response.content:
    if content_block.type == "tool_use":
        tool_name = content_block.name
        tool_input = content_block.input
        # 执行工具
```

### 3. Git 操作

使用 GitPython 库:

```python
from git import Repo

# 初始化仓库
repo = Repo(repo_path)

# 创建分支
new_branch = repo.create_head(branch_name)
new_branch.checkout()

# 添加文件
repo.index.add([file_path])

# 提交
commit = repo.index.commit(message)
```

### 4. 文件监控

**方案 1: watchdog**
```python
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class LogFileHandler(FileSystemEventHandler):
    def on_modified(self, event):
        # 处理文件修改
        pass

observer = Observer()
observer.schedule(handler, path, recursive=False)
observer.start()
```

**方案 2: 轮询**
```python
last_position = 0
while True:
    current_size = os.path.getsize(log_path)
    if current_size > last_position:
        with open(log_path, 'r') as f:
            f.seek(last_position)
            new_content = f.read()
            last_position = f.tell()
        # 处理新内容
    time.sleep(interval)
```

### 5. 飞书 Webhook

```python
import requests

card = {
    "msg_type": "interactive",
    "card": {...}
}

response = requests.post(
    webhook_url,
    json=card,
    timeout=10
)
```

## 安全考虑

### 1. 代码修改安全

- ✅ 修改前自动备份 (.backup)
- ✅ 只修改指定文件
- ✅ 运行测试验证
- ✅ 创建新分支，不直接修改主分支
- ✅ 需要人工 Review

### 2. API Key 安全

- ✅ 使用环境变量
- ✅ .env 文件不提交到 Git
- ✅ 提供 .env.example 模板

### 3. 修复限制

- ✅ 最大尝试次数限制
- ✅ 记录修复历史
- ✅ 避免无限循环修复

### 4. 错误处理

- ✅ 所有工具都有错误处理
- ✅ 返回统一的结果格式
- ✅ 记录详细的错误信息

## 性能优化

### 1. 日志读取

- 只读取最后 N 行
- 记录文件位置，避免重复读取
- 处理文件截断情况

### 2. LLM 调用

- 使用 Prompt Caching (Claude API 自动)
- 只传递必要的上下文
- 设置合理的 max_tokens

### 3. Git 操作

- 只提交修改的文件
- 避免频繁的 Git 操作
- 复用 Repo 对象

## 扩展性设计

### 1. 工具扩展

添加新工具只需:
1. 在 `ToolExecutor` 中实现方法
2. 在 `TOOLS` 列表中添加定义
3. LLM 自动学会使用

### 2. 通知扩展

支持多种通知方式:
- 飞书 (已实现)
- Slack (待实现)
- 钉钉 (待实现)
- 邮件 (待实现)

### 3. 监控扩展

支持多种监控源:
- 日志文件 (已实现)
- Webhook (待实现)
- 消息队列 (待实现)
- 监控系统 (待实现)

### 4. 修复策略扩展

支持不同的修复策略:
- 单文件修复 (已实现)
- 多文件修复 (待实现)
- 配置修复 (待实现)
- 依赖更新 (待实现)

## 测试策略

### 1. 单元测试

```python
# 测试工具执行器
def test_read_log():
    executor = ToolExecutor()
    result = executor.read_log(lines=10)
    assert result['success'] == True

# 测试 Traceback 解析
def test_parse_traceback():
    executor = ToolExecutor()
    result = executor.parse_traceback(sample_log)
    assert result['error_type'] == 'ZeroDivisionError'
```

### 2. 集成测试

```python
# 测试完整修复流程
def test_fix_workflow():
    agent = AutoFixAgent()
    result = agent.fix_error(sample_error_info)
    assert result['success'] == True
    assert result['test_passed'] == True
```

### 3. 端到端测试

```bash
# 启动服务
python demo_service/app.py &

# 启动 Agent
python main.py &

# 触发错误
python trigger_errors.py divide

# 验证修复
# 1. 检查 Git 分支
# 2. 检查代码变更
# 3. 检查飞书通知
```

## 部署建议

### 1. 开发环境

```bash
# 本地开发
python main.py
```

### 2. 生产环境

```bash
# 使用 systemd
sudo systemctl start auto-fix-agent

# 使用 Docker
docker-compose up -d

# 使用 Kubernetes
kubectl apply -f deployment.yaml
```

### 3. 监控和日志

- 使用 Prometheus 监控指标
- 使用 ELK 收集日志
- 设置告警规则

## 总结

本项目实现了一个完整的自动化修复系统，具有以下特点:

✅ **模块化设计**: 各组件职责清晰，易于维护和扩展
✅ **安全可靠**: 多重安全机制，确保代码安全
✅ **智能分析**: 使用 Claude API 进行智能分析和修复
✅ **完整工具链**: 从检测到通知的完整闭环
✅ **易于使用**: 简单的配置和启动流程
✅ **可扩展性**: 支持添加新工具和新功能

该系统可以作为基础框架，根据实际需求进行定制和扩展。
