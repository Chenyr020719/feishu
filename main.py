"""
主入口文件 - 启动 Agent
"""
import sys
import argparse
from agent.core import AutoFixAgent


def main():
    parser = argparse.ArgumentParser(description='Auto-Fix Agent - 自动修复服务错误')
    parser.add_argument(
        '--watchdog',
        action='store_true',
        help='使用 watchdog 监控(默认使用简单轮询)'
    )

    args = parser.parse_args()

    try:
        agent = AutoFixAgent()
        agent.run(use_watchdog=args.watchdog)
    except KeyboardInterrupt:
        print("\n\nAgent 已停止")
        sys.exit(0)
    except Exception as e:
        print(f"\n错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
