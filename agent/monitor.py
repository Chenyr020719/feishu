"""
日志监控器
"""
import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from typing import Callable, Optional
import config


class LogFileHandler(FileSystemEventHandler):
    """日志文件变化处理器"""

    def __init__(self, callback: Callable, log_path: str):
        self.callback = callback
        self.log_path = log_path
        self.last_position = 0

        # 初始化时读取文件大小
        if os.path.exists(log_path):
            self.last_position = os.path.getsize(log_path)

    def on_modified(self, event):
        """文件修改时触发"""
        if event.src_path == self.log_path:
            self._read_new_content()

    def _read_new_content(self):
        """读取新增的日志内容"""
        try:
            if not os.path.exists(self.log_path):
                return

            current_size = os.path.getsize(self.log_path)

            # 如果文件被截断(新大小小于上次位置)
            if current_size < self.last_position:
                self.last_position = 0

            # 读取新内容
            with open(self.log_path, 'r', encoding='utf-8') as f:
                f.seek(self.last_position)
                new_content = f.read()
                self.last_position = f.tell()

            if new_content.strip():
                self.callback(new_content)

        except Exception as e:
            print(f"读取日志失败: {e}")


class LogMonitor:
    """日志监控器"""

    def __init__(self, log_path: str = None, callback: Callable = None):
        self.log_path = log_path or config.SERVICE_LOG_PATH
        self.callback = callback
        self.observer: Optional[Observer] = None
        self.handler: Optional[LogFileHandler] = None

    def start(self):
        """启动监控"""
        if not self.callback:
            raise ValueError("必须提供 callback 函数")

        # 确保日志目录存在
        log_dir = os.path.dirname(self.log_path)
        os.makedirs(log_dir, exist_ok=True)

        # 创建日志文件(如果不存在)
        if not os.path.exists(self.log_path):
            open(self.log_path, 'a').close()

        self.handler = LogFileHandler(self.callback, self.log_path)
        self.observer = Observer()
        self.observer.schedule(self.handler, log_dir, recursive=False)
        self.observer.start()

        print(f"开始监控日志文件: {self.log_path}")

    def stop(self):
        """停止监控"""
        if self.observer:
            self.observer.stop()
            self.observer.join()
            print("日志监控已停止")

    def check_for_errors(self, content: str) -> bool:
        """
        检查内容中是否包含错误

        Args:
            content: 日志内容

        Returns:
            是否包含错误
        """
        error_keywords = [
            'ERROR',
            'Error',
            'Exception',
            'Traceback',
            'CRITICAL',
            'FATAL'
        ]

        return any(keyword in content for keyword in error_keywords)


def simple_monitor(log_path: str = None, check_interval: int = None):
    """
    简单的轮询监控(不使用 watchdog)

    Args:
        log_path: 日志文件路径
        check_interval: 检查间隔(秒)

    Yields:
        新的日志内容
    """
    log_path = log_path or config.SERVICE_LOG_PATH
    check_interval = check_interval or config.AGENT_CHECK_INTERVAL

    last_position = 0

    # 确保日志文件存在
    log_dir = os.path.dirname(log_path)
    os.makedirs(log_dir, exist_ok=True)
    if not os.path.exists(log_path):
        open(log_path, 'a').close()

    # 初始化位置
    if os.path.exists(log_path):
        last_position = os.path.getsize(log_path)

    print(f"开始监控日志文件: {log_path}")

    while True:
        try:
            if not os.path.exists(log_path):
                time.sleep(check_interval)
                continue

            current_size = os.path.getsize(log_path)

            # 文件被截断
            if current_size < last_position:
                last_position = 0

            # 有新内容
            if current_size > last_position:
                with open(log_path, 'r', encoding='utf-8') as f:
                    f.seek(last_position)
                    new_content = f.read()
                    last_position = f.tell()

                if new_content.strip():
                    yield new_content

            time.sleep(check_interval)

        except KeyboardInterrupt:
            print("\n监控已停止")
            break
        except Exception as e:
            print(f"监控错误: {e}")
            time.sleep(check_interval)
