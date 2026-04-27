"""
飞书机器人通知
"""
import requests
from typing import Dict, Any
import config


def send_fix_notification(error_info: Dict[str, Any], fix_description: str,
                         branch_name: str, commit_sha: str, test_passed: bool) -> Dict[str, Any]:
    """
    发送修复通知到飞书

    Args:
        error_info: 错误信息
        fix_description: 修复描述
        branch_name: 分支名称
        commit_sha: 提交 SHA
        test_passed: 测试是否通过

    Returns:
        发送结果
    """
    if not config.FEISHU_WEBHOOK_URL:
        return {
            "success": False,
            "error": "未配置飞书 Webhook URL"
        }

    # 构建卡片消息
    card = {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {
                    "content": "🤖 Bug 自动修复通知",
                    "tag": "plain_text"
                },
                "template": "green" if test_passed else "orange"
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "content": f"**错误类型**: {error_info.get('error_type', 'Unknown')}\n"
                                 f"**错误信息**: {error_info.get('error_message', 'N/A')}\n"
                                 f"**文件位置**: {error_info.get('file_path', 'N/A')}:{error_info.get('line_number', 'N/A')}",
                        "tag": "lark_md"
                    }
                },
                {
                    "tag": "hr"
                },
                {
                    "tag": "div",
                    "text": {
                        "content": f"**修复方案**: {fix_description}\n"
                                 f"**分支名称**: `{branch_name}`\n"
                                 f"**提交 SHA**: `{commit_sha[:8]}`\n"
                                 f"**测试状态**: {'✅ 通过' if test_passed else '⚠️ 失败'}",
                        "tag": "lark_md"
                    }
                },
                {
                    "tag": "hr"
                },
                {
                    "tag": "note",
                    "elements": [
                        {
                            "tag": "plain_text",
                            "content": "我发现了一个 Bug 并已为您修复，请 Review 代码变更"
                        }
                    ]
                },
                {
                    "tag": "action",
                    "actions": [
                        {
                            "tag": "button",
                            "text": {
                                "content": "查看代码变更",
                                "tag": "plain_text"
                            },
                            "type": "primary",
                            "url": f"https://github.com/your-repo/compare/{branch_name}"
                        }
                    ]
                }
            ]
        }
    }

    try:
        response = requests.post(
            config.FEISHU_WEBHOOK_URL,
            json=card,
            timeout=10
        )

        if response.status_code == 200:
            result = response.json()
            if result.get('code') == 0:
                return {"success": True}
            else:
                return {
                    "success": False,
                    "error": f"飞书 API 返回错误: {result.get('msg')}"
                }
        else:
            return {
                "success": False,
                "error": f"HTTP 错误: {response.status_code}"
            }

    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "请求超时"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def send_simple_notification(title: str, content: str) -> Dict[str, Any]:
    """
    发送简单文本通知

    Args:
        title: 标题
        content: 内容

    Returns:
        发送结果
    """
    if not config.FEISHU_WEBHOOK_URL:
        return {
            "success": False,
            "error": "未配置飞书 Webhook URL"
        }

    message = {
        "msg_type": "text",
        "content": {
            "text": f"{title}\n\n{content}"
        }
    }

    try:
        response = requests.post(
            config.FEISHU_WEBHOOK_URL,
            json=message,
            timeout=10
        )

        if response.status_code == 200:
            return {"success": True}
        else:
            return {
                "success": False,
                "error": f"HTTP 错误: {response.status_code}"
            }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# 测试函数
def test_notification():
    """测试飞书通知"""
    test_error_info = {
        "error_type": "ZeroDivisionError",
        "error_message": "division by zero",
        "file_path": "demo_service/app.py",
        "line_number": 42
    }

    result = send_fix_notification(
        error_info=test_error_info,
        fix_description="添加了除零检查",
        branch_name="auto-fix/test-123",
        commit_sha="abc123def456",
        test_passed=True
    )

    print(f"测试结果: {result}")


if __name__ == "__main__":
    test_notification()
