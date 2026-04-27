# 项目结构

```
flybook/
│
├── 📄 配置文件
│   ├── .env.example          # 环境变量模板
│   ├── .gitignore            # Git 忽略规则
│   ├── config.py             # 配置管理
│   └── requirements.txt      # Python 依赖
│
├── 📚 文档
│   ├── README.md             # 项目说明（中文）
│   ├── USAGE.md              # 使用指南（中文）
│   ├── DESIGN.md             # 实现方案（中文）
│   ├── DELIVERY.md           # 交付清单（中文）
│   ├── 方案总结.md           # 方案总结（中文）
│   └── project.md            # 项目文档
│
├── 🤖 Agent 核心模块
│   ├── agent/
│   │   ├── __init__.py       # 模块初始化
│   │   ├── core.py           # Agent 主逻辑 (~250 行)
│   │   ├── llm.py            # Claude API 集成 (~150 行)
│   │   ├── monitor.py        # 日志监控 (~150 行)
│   │   └── tools.py          # 工具执行器 (~350 行)
│
├── 🌐 演示 Web 服务
│   ├── demo_service/
│   │   ├── __init__.py       # 模块初始化
│   │   ├── app.py            # Flask 服务 (~95 行)
│   │   ├── pyproject.toml    # 项目配置
│   │   └── tests/
│   │       ├── __init__.py   # 测试模块初始化
│   │       └── test_app.py   # 测试用例
│
├── 📢 通知模块
│   ├── notifications/
│   │   ├── __init__.py       # 模块初始化
│   │   └── feishu.py         # 飞书机器人 (~150 行)
│
├── 🛠️ 工具脚本
│   ├── main.py               # 主入口
│   ├── trigger_errors.py     # 错误触发器
│   ├── setup.sh              # 快速安装脚本
│   └── demo.sh               # 自动演示脚本
│
└── 📁 运行时目录
    └── logs/                 # 日志目录（运行时创建）
        └── service.log       # 服务日志

```

## 文件说明

### 核心代码文件

| 文件 | 行数 | 说明 |
|------|------|------|
| `agent/core.py` | ~250 | Agent 主逻辑，协调整个修复流程 |
| `agent/tools.py` | ~350 | 工具执行器，实现 5 个工具 |
| `agent/llm.py` | ~150 | Claude API 集成和分析 |
| `agent/monitor.py` | ~150 | 日志监控系统 |
| `demo_service/app.py` | ~95 | Flask Web 服务（包含 3 个 bug） |
| `notifications/feishu.py` | ~150 | 飞书机器人集成 |
| `main.py` | ~30 | 主入口 |
| `trigger_errors.py` | ~70 | 错误触发器 |
| `config.py` | ~25 | 配置管理 |

**总计**: ~1345 行代码

### 文档文件

| 文件 | 说明 |
|------|------|
| `README.md` | 项目说明，包含功能介绍、快速开始、技术栈等 |
| `USAGE.md` | 详细的使用指南和演示步骤 |
| `DESIGN.md` | 技术架构和实现方案 |
| `DELIVERY.md` | 交付清单和演示视频脚本 |
| `方案总结.md` | 完整的方案总结 |

### 配置文件

| 文件 | 说明 |
|------|------|
| `.env.example` | 环境变量模板 |
| `config.py` | 配置管理代码 |
| `requirements.txt` | Python 依赖列表 |
| `.gitignore` | Git 忽略规则 |

### 脚本文件

| 文件 | 说明 |
|------|------|
| `setup.sh` | 快速安装脚本（自动安装依赖、初始化 Git） |
| `demo.sh` | 自动演示脚本（自动运行完整演示） |

## 模块依赖关系

```
main.py
  └── agent/core.py (AutoFixAgent)
       ├── agent/llm.py (ClaudeAnalyzer)
       │    └── anthropic (Claude API)
       ├── agent/tools.py (ToolExecutor)
       │    ├── git (GitPython)
       │    └── subprocess (pytest)
       ├── agent/monitor.py (LogMonitor)
       │    └── watchdog
       └── notifications/feishu.py
            └── requests

demo_service/app.py
  └── flask
```

## 数据流

```
日志文件 (logs/service.log)
    ↓
LogMonitor (agent/monitor.py)
    ↓
AutoFixAgent (agent/core.py)
    ↓
ToolExecutor (agent/tools.py)
    ├── read_log()
    ├── read_code()
    ├── modify_code()
    ├── run_test()
    └── git_commit()
    ↓
ClaudeAnalyzer (agent/llm.py)
    ↓
FeishuNotifier (notifications/feishu.py)
```

## 运行时文件

运行时会生成以下文件：

```
logs/
  └── service.log           # 服务日志

demo_service/
  ├── .git/                 # Git 仓库
  ├── *.backup              # 代码备份文件
  └── __pycache__/          # Python 缓存

agent.log                   # Agent 日志（demo.sh 生成）
```

## 环境要求

- Python 3.10+
- pip
- Git
- 网络连接（访问 Claude API 和飞书 API）

## 依赖包

```
anthropic>=0.25.0         # Claude API
flask>=3.0.0              # Web 框架
watchdog>=4.0.0           # 文件监控
GitPython>=3.1.0          # Git 操作
pytest>=8.0.0             # 测试框架
requests>=2.31.0          # HTTP 请求
python-dotenv>=1.0.0      # 环境变量
colorama>=0.4.6           # 终端颜色
```

## 项目统计

- **总文件数**: 24 个
- **Python 文件**: 11 个
- **Markdown 文档**: 6 个
- **Shell 脚本**: 2 个
- **配置文件**: 5 个
- **代码总行数**: ~1345 行
- **文档总字数**: ~15000 字

---

**项目结构清晰，模块化设计，易于理解和扩展！** 🎯
