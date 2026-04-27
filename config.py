import os
from dotenv import load_dotenv

load_dotenv()

# 豆包 API
DOUBAO_API_KEY = os.getenv("DOUBAO_API_KEY", "")
DOUBAO_ENDPOINT = os.getenv("DOUBAO_ENDPOINT", "https://ark.cn-beijing.volces.com/api/v3/chat/completions")

# Feishu
FEISHU_WEBHOOK_URL = os.getenv("FEISHU_WEBHOOK_URL", "")

# Service
SERVICE_LOG_PATH = os.getenv("SERVICE_LOG_PATH", "./logs/service.log")
SERVICE_PORT = int(os.getenv("SERVICE_PORT", "5000"))

# Git
GIT_REPO_PATH = os.getenv("GIT_REPO_PATH", "./demo_service")
GIT_USER_NAME = os.getenv("GIT_USER_NAME", "Auto-Fix-Agent")
GIT_USER_EMAIL = os.getenv("GIT_USER_EMAIL", "agent@example.com")

# Agent
AGENT_CHECK_INTERVAL = int(os.getenv("AGENT_CHECK_INTERVAL", "10"))
AGENT_MAX_FIX_ATTEMPTS = int(os.getenv("AGENT_MAX_FIX_ATTEMPTS", "3"))
