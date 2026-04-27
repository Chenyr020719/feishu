# 豆包 API 配置指南

本项目已修改为使用**豆包 2.0 Pro** 模型，而不是 Claude API。

## 获取豆包 API Key

### 1. 注册火山引擎账号

访问 [火山引擎控制台](https://console.volcengine.com/)，注册并登录账号。

### 2. 开通豆包服务

1. 进入 [豆包大模型](https://www.volcengine.com/product/doubao) 页面
2. 点击"立即使用"或"控制台"
3. 开通豆包服务

### 3. 创建 API Key

1. 进入 [API 密钥管理](https://console.volcengine.com/ark/region:ark+cn-beijing/apiKey)
2. 点击"创建 API Key"
3. 复制生成的 API Key

### 4. 获取接入点 (Endpoint)

豆包 API 的默认接入点：
```
https://ark.cn-beijing.volces.com/api/v3/chat/completions
```

如果你使用的是其他区域或自定义接入点，请根据实际情况修改。

## 配置环境变量

编辑 `.env` 文件：

```bash
# 豆包 API 配置
DOUBAO_API_KEY=your_doubao_api_key_here
DOUBAO_ENDPOINT=https://ark.cn-beijing.volces.com/api/v3/chat/completions

# 飞书 Webhook URL
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_webhook_token

# 其他配置...
```

## 豆包 API 调用说明

### 请求格式

```python
import requests

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "doubao-pro-32k",  # 豆包 2.0 Pro 模型
    "messages": [
        {"role": "system", "content": "系统提示"},
        {"role": "user", "content": "用户消息"}
    ],
    "temperature": 0.3,
    "max_tokens": 4096
}

response = requests.post(
    "https://ark.cn-beijing.volces.com/api/v3/chat/completions",
    headers=headers,
    json=payload
)
```

### 响应格式

```json
{
    "choices": [
        {
            "message": {
                "role": "assistant",
                "content": "模型返回的内容"
            }
        }
    ]
}
```

## 与 Claude API 的区别

| 特性 | Claude API | 豆包 API |
|------|-----------|---------|
| Tool Use | 支持原生 Tool Use | 需要通过 Prompt 引导返回 JSON |
| 响应格式 | 结构化的 content blocks | 纯文本或 JSON 字符串 |
| 模型名称 | claude-opus-4-6 | doubao-pro-32k |
| API 格式 | Anthropic SDK | OpenAI 兼容格式 |

## 代码修改说明

### 1. LLM 分析器 (agent/llm.py)

- 类名从 `ClaudeAnalyzer` 改为 `DoubaoAnalyzer`
- 使用 `requests` 库直接调用 HTTP API
- 通过 Prompt 引导模型返回 JSON 格式
- 添加代码提取逻辑处理非 JSON 响应

### 2. Agent 核心 (agent/core.py)

- 导入 `DoubaoAnalyzer` 而不是 `ClaudeAnalyzer`
- 修改响应解析逻辑，处理字典格式而不是 Tool Use

### 3. 配置文件

- `config.py`: 添加 `DOUBAO_API_KEY` 和 `DOUBAO_ENDPOINT`
- `.env.example`: 更新配置模板
- `requirements.txt`: 移除 `anthropic` 依赖

## 测试豆包 API

创建测试脚本 `test_doubao.py`：

```python
import requests
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("DOUBAO_API_KEY")
endpoint = os.getenv("DOUBAO_ENDPOINT")

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "doubao-pro-32k",
    "messages": [
        {"role": "user", "content": "你好，请介绍一下你自己"}
    ],
    "temperature": 0.7,
    "max_tokens": 100
}

response = requests.post(endpoint, headers=headers, json=payload)
print(response.json())
```

运行测试：
```bash
python test_doubao.py
```

## 常见问题

### Q: API Key 无效？

A: 检查以下几点：
1. API Key 是否正确复制
2. 是否已开通豆包服务
3. 账户是否有余额

### Q: 接入点连接失败？

A: 检查：
1. 网络连接是否正常
2. Endpoint URL 是否正确
3. 是否需要配置代理

### Q: 模型返回格式不对？

A: 豆包可能返回纯文本而不是 JSON，代码中已添加：
- JSON 解析
- 代码块提取
- 容错处理

### Q: 如何切换回 Claude？

A: 如果需要切换回 Claude API：
1. 恢复 `requirements.txt` 中的 `anthropic` 依赖
2. 将 `DoubaoAnalyzer` 改回 `ClaudeAnalyzer`
3. 恢复原来的 Tool Use 逻辑

## 费用说明

豆包 API 按 Token 计费，具体价格请参考：
https://www.volcengine.com/docs/82379/1099320

建议：
- 设置每日消费限额
- 监控 API 调用次数
- 优化 Prompt 减少 Token 消耗

## 技术支持

- 豆包文档: https://www.volcengine.com/docs/82379
- 火山引擎控制台: https://console.volcengine.com/
- API 参考: https://www.volcengine.com/docs/82379/1099320

---

**配置完成后，即可使用豆包 2.0 Pro 进行自动修复！** 🚀
