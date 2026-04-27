# 🤖 Auto-Fix Agent - 基于 Agent 的服务自动化修复系统

一个智能的自动化修复系统，能够监控 Web 服务，自动检测错误，使用大模型分析问题并生成修复方案，最后通过飞书通知开发者。

## ✨ 功能特性

- 🔍 **实时监控**: 监控服务日志，自动检测错误和异常
- 🧠 **智能分析**: 使用 Claude API 分析错误根因并生成修复方案
- 🛠️ **自动修复**: 自动修改代码、运行测试、提交到 Git
- 📢 **飞书通知**: 通过飞书卡片通知开发者，包含详细的修复信息
- 🔧 **工具集成**: 完整的 Tool Use 能力（Read Log, Read Code, Modify Code, Run Test, Git Commit）

## 🏗️ 系统架构

```
┌─────────────────┐
│  Web Service    │  演示服务（包含故意的 bug）
└────────┬────────┘
         │ 错误日志
         ▼
┌─────────────────┐
│  Log Monitor    │  日志监控器
└────────┬────────┘
         │ 触发
         ▼
┌─────────────────┐
│   Agent Core    │  Agent 核心（LLM 分析 + 决策）
└────────┬────────┘
         │ 调用工具
         ▼
┌─────────────────┐
│   Tool Layer    │  工具层（读日志、改代码、测试、提交）
└────────┬────────┘
         │ 结果
         ▼
┌─────────────────┐
│ Feishu Notify   │  飞书通知
└─────────────────┘
```

## 📦 项目结构

```
flybook/
├── agent/                  # Agent 核心模块
│   ├── __init__.py
│   ├── core.py            # Agent 主逻辑
│   ├── llm.py             # Claude API 集成
│   ├── monitor.py         # 日志监控
│   └── tools.py           # 工具执行器
├── demo_service/          # 演示 Web 服务
│   ├── app.py            # Flask 服务（包含 bug）
│   └── tests/            # 测试用例
│       └── test_app.py
├── notifications/         # 通知模块
│   ├── __init__.py
│   └── feishu.py         # 飞书机器人
├── logs/                 # 日志目录
├── config.py             # 配置文件
├── main.py               # 主入口
├── trigger_errors.py     # 错误触发器（用于演示）
├── requirements.txt      # 依赖
└── README.md            # 本文档
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
# Claude API Key（必需）
ANTHROPIC_API_KEY=your_api_key_here

# 飞书 Webhook URL（必需）
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_webhook_token

# 其他配置（可选）
SERVICE_LOG_PATH=./logs/service.log
SERVICE_PORT=5000
AGENT_CHECK_INTERVAL=10
AGENT_MAX_FIX_ATTEMPTS=3
```

#### 获取 Claude API Key

1. 访问 [Anthropic Console](https://console.anthropic.com/)
2. 创建 API Key
3. 复制到 `.env` 文件

#### 获取飞书 Webhook URL

1. 在飞书群聊中添加「自定义机器人」
2. 复制 Webhook URL
3. 粘贴到 `.env` 文件

### 3. 初始化 Git 仓库

Agent 需要 Git 仓库来提交修复：

```bash
cd demo_service
git init
git add .
git commit -m "Initial commit"
cd ..
```

### 4. 启动演示服务

在终端 1 中启动 Web 服务：

```bash
python demo_service/app.py
```

服务将在 `http://localhost:5000` 启动。

### 5. 启动 Agent

在终端 2 中启动 Agent：

```bash
python main.py
```

Agent 将开始监控日志文件。

### 6. 触发错误

在终端 3 中触发错误：

```bash
# 触发除零错误
python trigger_errors.py divide

# 触发类型错误
python trigger_errors.py type

# 触发 None 错误
python trigger_errors.py none

# 触发所有错误
python trigger_errors.py
```

## 🎬 演示流程

1. **触发错误**: 运行 `trigger_errors.py` 向服务发送错误请求
2. **检测错误**: Agent 监控到日志中的错误信息
3. **分析问题**: Agent 使用 Claude API 分析错误原因
4. **生成修复**: Claude 生成修复代码
5. **应用修复**: Agent 自动修改代码文件
6. **运行测试**: Agent 运行测试验证修复
7. **提交代码**: Agent 创建新分支并提交修复
8. **发送通知**: Agent 通过飞书通知开发者

## 🐛 演示服务中的 Bug

演示服务包含 3 个故意的 bug：

### 1. 除零错误 (`/api/divide`)

```python
# Bug: 没有检查 y 是否为 0
result = x / y
```

**触发方式**:
```bash
curl -X POST http://localhost:5000/api/divide \
  -H "Content-Type: application/json" \
  -d '{"x": 10, "y": 0}'
```

### 2. 类型错误 (`/api/user/<user_id>`)

```python
# Bug: user_id 是字符串，但直接进行数学运算
user_score = user_id + 100
```

**触发方式**:
```bash
curl http://localhost:5000/api/user/123
```

### 3. None 值错误 (`/api/process`)

```python
# Bug: items 可能是 None
total = sum(items)
```

**触发方式**:
```bash
curl -X POST http://localhost:5000/api/process \
  -H "Content-Type: application/json" \
  -d '{}'
```

## 🔧 Agent 工具说明

Agent 具备以下工具能力：

### 1. read_log
读取服务日志文件，获取错误信息。

### 2. read_code
读取代码文件内容，支持指定行范围。

### 3. modify_code
修改代码文件，应用修复方案。

### 4. run_test
运行测试用例，验证修复是否有效。

### 5. git_commit
提交代码到 Git 仓库，自动创建新分支。

## 📊 工作流程详解

```
1. 监控日志
   ↓
2. 检测到错误
   ↓
3. 解析 Traceback
   ├─ 错误类型
   ├─ 错误消息
   ├─ 文件路径
   └─ 行号
   ↓
4. 读取出错代码
   ↓
5. LLM 分析
   ├─ 理解错误原因
   ├─ 生成修复方案
   └─ 返回修改后的代码
   ↓
6. 应用修复
   ↓
7. 运行测试
   ├─ 通过 → 继续
   └─ 失败 → 记录但继续
   ↓
8. Git 提交
   ├─ 创建新分支
   ├─ 提交修改
   └─ 生成提交信息
   ↓
9. 飞书通知
   ├─ 错误信息
   ├─ 修复描述
   ├─ 分支名称
   ├─ 测试状态
   └─ 查看链接
```

## 🧪 运行测试

```bash
# 运行所有测试
pytest demo_service/tests/ -v

# 运行特定测试
pytest demo_service/tests/test_app.py::test_divide_by_zero -v
```

## 📝 配置说明

### 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `ANTHROPIC_API_KEY` | Claude API Key | 必需 |
| `FEISHU_WEBHOOK_URL` | 飞书 Webhook URL | 必需 |
| `SERVICE_LOG_PATH` | 日志文件路径 | `./logs/service.log` |
| `SERVICE_PORT` | 服务端口 | `5000` |
| `GIT_REPO_PATH` | Git 仓库路径 | `./demo_service` |
| `GIT_USER_NAME` | Git 用户名 | `Auto-Fix-Agent` |
| `GIT_USER_EMAIL` | Git 邮箱 | `agent@example.com` |
| `AGENT_CHECK_INTERVAL` | 检查间隔（秒） | `10` |
| `AGENT_MAX_FIX_ATTEMPTS` | 最大修复尝试次数 | `3` |

### 命令行参数

```bash
python main.py [--watchdog]
```

- `--watchdog`: 使用 watchdog 库进行文件监控（默认使用简单轮询）

## 🎯 技术栈

- **LLM**: Claude Opus 4.6 (Anthropic API)
- **Web 框架**: Flask
- **测试框架**: pytest
- **Git 操作**: GitPython
- **文件监控**: watchdog
- **HTTP 请求**: requests
- **配置管理**: python-dotenv

## 📈 扩展建议

### 1. 支持更多错误类型
- 数据库错误
- 网络超时
- 内存泄漏
- 性能问题

### 2. 增强修复能力
- 多文件修复
- 依赖更新
- 配置调整
- 数据库迁移

### 3. 集成更多工具
- GitHub API（自动创建 PR）
- Slack 通知
- 钉钉通知
- 邮件通知

### 4. 监控增强
- 性能指标监控
- 错误趋势分析
- 修复成功率统计
- 自动生成报告

### 5. 安全增强
- 代码审查集成
- 安全扫描
- 权限控制
- 审计日志

## ⚠️ 注意事项

1. **API Key 安全**: 不要将 API Key 提交到代码仓库
2. **测试环境**: 建议先在测试环境验证
3. **人工审查**: Agent 修复后需要人工 Review
4. **备份数据**: 修改前会自动备份原文件（.backup）
5. **修复限制**: 每个错误最多尝试修复 3 次

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 👥 作者

Auto-Fix-Agent Team

## 📞 联系方式

如有问题，请通过以下方式联系：
- 提交 GitHub Issue
- 发送邮件到 support@example.com

---

**祝您使用愉快！🎉**
