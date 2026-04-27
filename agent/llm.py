"""
豆包 LLM 分析器
"""
import requests
import json
import time
from typing import Dict, Any, List
import config


class DoubaoAnalyzer:
    """使用豆包 API 进行错误分析和代码修复"""

    def __init__(self):
        self.api_key = config.DOUBAO_API_KEY
        self.endpoint = config.DOUBAO_ENDPOINT
        self.model = "ep-20260423222610-xbx2l"  # 豆包 2.0 Pro
        self.request_timeout = config.DOUBAO_REQUEST_TIMEOUT
        self.connect_timeout = config.DOUBAO_CONNECT_TIMEOUT
        self.max_retries = config.DOUBAO_MAX_RETRIES
        self.retry_backoff_seconds = config.DOUBAO_RETRY_BACKOFF_SECONDS
        self.max_tokens = config.DOUBAO_MAX_TOKENS
        self.max_context_chars = config.DOUBAO_MAX_CONTEXT_CHARS

    def analyze_and_fix(self, error_info: Dict[str, Any], code_content: str,
                       tools: List[Dict]) -> Dict[str, Any]:
        """
        分析错误并生成修复方案

        Args:
            error_info: 错误信息
            code_content: 代码内容
            tools: 可用工具列表

        Returns:
            分析结果和修复建议
        """
        system_prompt = """你是一个专业的代码修复 Agent。你的任务是:
1. 分析错误的根本原因
2. 提供安全、可靠的修复方案
3. 确保修复后代码符合最佳实践
4. 生成清晰的修复说明

修复原则:
- 优先考虑安全性和健壮性
- 添加必要的输入验证
- 保持代码简洁清晰
- 添加适当的错误处理
- 不要过度设计

请直接返回修复后的完整代码，格式为 JSON:
{
    "analysis": "错误原因分析",
    "fix_description": "修复描述",
    "fixed_code": "修复后的完整代码",
    "file_path": "文件路径"
}
"""

        traceback_text = self._truncate_text(
            str(error_info.get('full_traceback', '')),
            self.max_context_chars // 2
        )
        code_text = self._truncate_text(code_content, self.max_context_chars)

        user_message = f"""请分析以下错误并提供修复方案:

错误类型: {error_info.get('error_type')}
错误信息: {error_info.get('error_message')}
文件路径: {error_info.get('file_path')}
行号: {error_info.get('line_number')}

完整 Traceback:
{traceback_text}

当前代码:
```python
{code_text}
```

请提供修复后的完整代码。
"""

        try:
            # 调用豆包 API
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                "temperature": 0.3,
                "max_tokens": self.max_tokens
            }

            api_result = self._request_with_retry(headers, payload)
            if not api_result['success']:
                return api_result

            result = api_result['data']

            # 解析豆包返回的内容
            content = result.get("choices", [{}])[0].get("message", {}).get("content", "")

            # 尝试解析 JSON 格式的响应
            try:
                fix_data = json.loads(content)
            except:
                # 如果不是 JSON，尝试提取代码块
                fix_data = {
                    "analysis": "自动分析",
                    "fix_description": "代码修复",
                    "fixed_code": self._extract_code(content),
                    "file_path": error_info.get('file_path', 'app.py')
                }

            return {
                "success": True,
                "response": fix_data,
                "raw_content": content
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def _request_with_retry(self, headers: Dict[str, str], payload: Dict[str, Any]) -> Dict[str, Any]:
        """调用豆包 API,在超时和临时性失败时自动重试。"""
        retryable_status_codes = {408, 409, 429, 500, 502, 503, 504}
        last_error = "未知错误"

        for attempt in range(self.max_retries + 1):
            try:
                response = requests.post(
                    self.endpoint,
                    headers=headers,
                    json=payload,
                    timeout=(self.connect_timeout, self.request_timeout)
                )

                if response.status_code == 200:
                    try:
                        return {"success": True, "data": response.json()}
                    except ValueError as exc:
                        return {
                            "success": False,
                            "error": f"API 返回非 JSON 数据: {exc}"
                        }

                response_text = response.text[:500]
                last_error = f"API 请求失败: {response.status_code} - {response_text}"

                if response.status_code not in retryable_status_codes:
                    return {"success": False, "error": last_error}

            except requests.exceptions.Timeout as exc:
                last_error = f"请求超时: {exc}"
            except requests.exceptions.RequestException as exc:
                last_error = f"网络错误: {exc}"

            if attempt < self.max_retries:
                wait_seconds = self.retry_backoff_seconds * (2 ** attempt)
                time.sleep(wait_seconds)

        return {
            "success": False,
            "error": f"重试后仍失败: {last_error}"
        }

    def _truncate_text(self, text: str, max_chars: int) -> str:
        """限制上下文长度,避免请求过大导致超时。"""
        if len(text) <= max_chars:
            return text

        head = text[: max_chars // 2]
        tail = text[-(max_chars // 2):]
        return f"{head}\n\n... [已截断过长内容] ...\n\n{tail}"

    def _extract_code(self, content: str) -> str:
        """从响应中提取代码"""
        # 尝试提取 ```python 代码块
        import re
        code_pattern = r'```python\n(.*?)\n```'
        matches = re.findall(code_pattern, content, re.DOTALL)
        if matches:
            return matches[0]

        # 尝试提取 ``` 代码块
        code_pattern = r'```\n(.*?)\n```'
        matches = re.findall(code_pattern, content, re.DOTALL)
        if matches:
            return matches[0]

        # 返回原内容
        return content

    def generate_commit_message(self, error_info: Dict[str, Any], fix_description: str) -> str:
        """
        生成提交信息

        Args:
            error_info: 错误信息
            fix_description: 修复描述

        Returns:
            提交信息
        """
        error_type = error_info.get('error_type', 'Unknown')
        file_path = error_info.get('file_path', 'unknown')

        message = f"""🤖 Auto-fix: {error_type} in {file_path}

Error: {error_info.get('error_message', 'N/A')}
Line: {error_info.get('line_number', 'N/A')}

Fix: {fix_description}

This commit was automatically generated by Auto-Fix-Agent.
"""
        return message

    def generate_pr_description(self, error_info: Dict[str, Any],
                               fix_description: str, test_result: Dict[str, Any]) -> str:
        """
        生成 PR 描述

        Args:
            error_info: 错误信息
            fix_description: 修复描述
            test_result: 测试结果

        Returns:
            PR 描述
        """
        description = f"""## 🤖 自动修复报告

### 错误信息
- **类型**: {error_info.get('error_type')}
- **消息**: {error_info.get('error_message')}
- **文件**: {error_info.get('file_path')}
- **行号**: {error_info.get('line_number')}

### 修复方案
{fix_description}

### 测试结果
- **状态**: {'✅ 通过' if test_result.get('passed') else '❌ 失败'}
- **退出码**: {test_result.get('exit_code')}

### Traceback
```
{error_info.get('full_traceback', 'N/A')}
```

---
*此 PR 由 Auto-Fix-Agent 自动生成*
"""
        return description
