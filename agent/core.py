"""
Agent 核心逻辑
"""
import time
from typing import Dict, Any, Optional
from .tools import ToolExecutor, TOOLS
from .llm import DoubaoAnalyzer
from .monitor import LogMonitor, simple_monitor
import config


class AutoFixAgent:
    """自动修复 Agent"""

    def __init__(self):
        self.tool_executor = ToolExecutor()
        self.llm_analyzer = DoubaoAnalyzer()
        self.monitor = None
        self.fix_attempts = {}  # 记录修复尝试次数

    def handle_log_update(self, new_content: str):
        """
        处理日志更新

        Args:
            new_content: 新的日志内容
        """
        # 检查是否包含错误
        if not self._contains_error(new_content):
            return

        print(f"\n{'='*60}")
        print("检测到错误!")
        print(f"{'='*60}")

        # 解析错误信息
        error_info = self.tool_executor.parse_traceback(new_content)
        if not error_info:
            print("无法解析错误信息")
            return

        print(f"错误类型: {error_info['error_type']}")
        print(f"错误消息: {error_info['error_message']}")
        print(f"文件: {error_info['file_path']}")
        print(f"行号: {error_info['line_number']}")

        # 检查是否已经尝试修复过多次
        error_key = f"{error_info['error_type']}:{error_info['file_path']}:{error_info['line_number']}"
        if error_key in self.fix_attempts:
            if self.fix_attempts[error_key] >= config.AGENT_MAX_FIX_ATTEMPTS:
                print(f"已达到最大修复尝试次数 ({config.AGENT_MAX_FIX_ATTEMPTS}),跳过")
                return
            self.fix_attempts[error_key] += 1
        else:
            self.fix_attempts[error_key] = 1

        print(f"\n开始自动修复 (尝试 {self.fix_attempts[error_key]}/{config.AGENT_MAX_FIX_ATTEMPTS})...")

        # 执行修复流程
        result = self.fix_error(error_info)

        if result['success']:
            print("\n✅ 修复成功!")
            print(f"分支: {result.get('branch')}")
            print(f"提交: {result.get('commit_sha')}")
        else:
            print(f"\n❌ 修复失败: {result.get('error')}")

    def fix_error(self, error_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        修复错误的完整流程

        Args:
            error_info: 错误信息

        Returns:
            修复结果
        """
        try:
            # 1. 读取出错的代码文件
            print("\n[1/6] 读取代码文件...")
            file_path = self._extract_relative_path(error_info['file_path'])
            code_result = self.tool_executor.read_code(file_path)

            if not code_result['success']:
                return {"success": False, "error": f"读取代码失败: {code_result['error']}"}

            code_content = code_result['content']
            print(f"✓ 已读取 {file_path} ({code_result['total_lines']} 行)")

            # 2. 使用 LLM 分析并生成修复
            print("\n[2/6] 分析错误并生成修复方案...")
            analysis_result = self.llm_analyzer.analyze_and_fix(
                error_info, code_content, TOOLS
            )

            if not analysis_result['success']:
                return {"success": False, "error": f"LLM 分析失败: {analysis_result['error']}"}

            response = analysis_result['response']
            print("✓ 已生成修复方案")

            # 3. 应用修复（豆包返回 JSON 格式）
            print("\n[3/6] 应用修复...")
            fix_applied = False
            fix_description = ""

            # 豆包返回的是字典格式
            if isinstance(response, dict):
                fixed_code = response.get('fixed_code', '')
                fix_description = response.get('fix_description', '代码修复')

                if fixed_code:
                    modify_result = self.tool_executor.modify_code(
                        file_path,
                        fixed_code
                    )
                    if modify_result['success']:
                        fix_applied = True
                        print(f"✓ {fix_description}")
                    else:
                        return {"success": False, "error": f"应用修复失败: {modify_result['error']}"}

            if not fix_applied:
                return {"success": False, "error": "LLM 没有生成代码修改"}

            # 4. 运行测试
            print("\n[4/6] 运行测试...")
            test_result = self.tool_executor.run_test()

            if test_result['success']:
                print("✓ 测试通过")
            else:
                print(f"⚠ 测试失败 (退出码: {test_result['exit_code']})")
                # 即使测试失败也继续,让人工审查

            # 5. 提交到 Git
            print("\n[5/6] 提交修复...")
            commit_message = self.llm_analyzer.generate_commit_message(
                error_info, fix_description
            )

            commit_result = self.tool_executor.git_commit(
                message=commit_message,
                files=[file_path],
                create_branch=True
            )

            if not commit_result['success']:
                return {"success": False, "error": f"Git 提交失败: {commit_result['error']}"}

            print(f"✓ 已提交到分支 {commit_result['branch']}")

            # 6. 发送飞书通知
            print("\n[6/6] 发送飞书通知...")
            from notifications.feishu import send_fix_notification

            pr_description = self.llm_analyzer.generate_pr_description(
                error_info, fix_description, test_result
            )

            notification_result = send_fix_notification(
                error_info=error_info,
                fix_description=fix_description,
                branch_name=commit_result['branch'],
                commit_sha=commit_result['commit_sha'],
                test_passed=test_result['success']
            )

            if notification_result['success']:
                print("✓ 已发送飞书通知")
            else:
                print(f"⚠ 飞书通知发送失败: {notification_result.get('error')}")

            return {
                "success": True,
                "branch": commit_result['branch'],
                "commit_sha": commit_result['commit_sha'],
                "test_passed": test_result['success'],
                "notification_sent": notification_result['success']
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _contains_error(self, content: str) -> bool:
        """检查内容是否包含错误"""
        error_keywords = ['ERROR', 'Error', 'Exception', 'Traceback', 'CRITICAL']
        return any(keyword in content for keyword in error_keywords)

    def _extract_relative_path(self, full_path: str) -> str:
        """从完整路径提取相对路径"""
        # 移除常见的前缀
        if '/demo_service/' in full_path:
            return full_path.split('/demo_service/')[-1]
        elif 'demo_service/' in full_path:
            return full_path.split('demo_service/')[-1]
        else:
            # 返回文件名
            return full_path.split('/')[-1]

    def run(self, use_watchdog: bool = False):
        """
        运行 Agent

        Args:
            use_watchdog: 是否使用 watchdog 监控(默认使用简单轮询)
        """
        print("="*60)
        print("Auto-Fix Agent 启动")
        print("="*60)
        print(f"监控日志: {config.SERVICE_LOG_PATH}")
        print(f"检查间隔: {config.AGENT_CHECK_INTERVAL} 秒")
        print(f"最大修复尝试: {config.AGENT_MAX_FIX_ATTEMPTS} 次")
        print("="*60)

        if use_watchdog:
            # 使用 watchdog 监控
            self.monitor = LogMonitor(callback=self.handle_log_update)
            self.monitor.start()

            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n正在停止...")
                self.monitor.stop()
        else:
            # 使用简单轮询
            try:
                for new_content in simple_monitor():
                    self.handle_log_update(new_content)
            except KeyboardInterrupt:
                print("\n正在停止...")


if __name__ == "__main__":
    agent = AutoFixAgent()
    agent.run()
