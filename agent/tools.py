"""
工具执行器 - 实现 Agent 所需的所有工具
"""
import os
import subprocess
import re
from typing import Dict, Any, List, Optional
from git import Repo, GitCommandError
import config


class ToolExecutor:
    """工具执行器类"""

    def __init__(self, repo_path: str = None):
        self.repo_path = repo_path or config.GIT_REPO_PATH
        self.log_path = config.SERVICE_LOG_PATH

    def read_log(self, lines: int = 100) -> Dict[str, Any]:
        """
        读取日志文件

        Args:
            lines: 读取最后 N 行

        Returns:
            包含日志内容的字典
        """
        try:
            if not os.path.exists(self.log_path):
                return {
                    "success": False,
                    "error": f"日志文件不存在: {self.log_path}"
                }

            with open(self.log_path, 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
                recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines

            return {
                "success": True,
                "content": ''.join(recent_lines),
                "total_lines": len(all_lines),
                "returned_lines": len(recent_lines)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def read_code(self, file_path: str, start_line: int = None, end_line: int = None) -> Dict[str, Any]:
        """
        读取代码文件

        Args:
            file_path: 文件路径(相对于 repo_path)
            start_line: 起始行号(可选)
            end_line: 结束行号(可选)

        Returns:
            包含代码内容的字典
        """
        try:
            full_path = os.path.join(self.repo_path, file_path)

            if not os.path.exists(full_path):
                return {
                    "success": False,
                    "error": f"文件不存在: {full_path}"
                }

            with open(full_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            if start_line is not None and end_line is not None:
                # 返回指定行范围
                selected_lines = lines[start_line-1:end_line]
                content = ''.join(selected_lines)
            else:
                content = ''.join(lines)

            return {
                "success": True,
                "file_path": file_path,
                "content": content,
                "total_lines": len(lines)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def modify_code(self, file_path: str, new_content: str) -> Dict[str, Any]:
        """
        修改代码文件

        Args:
            file_path: 文件路径(相对于 repo_path)
            new_content: 新的文件内容

        Returns:
            操作结果
        """
        try:
            full_path = os.path.join(self.repo_path, file_path)

            # 备份原文件
            if os.path.exists(full_path):
                backup_path = full_path + '.backup'
                with open(full_path, 'r', encoding='utf-8') as f:
                    backup_content = f.read()
                with open(backup_path, 'w', encoding='utf-8') as f:
                    f.write(backup_content)

            # 写入新内容
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(new_content)

            return {
                "success": True,
                "file_path": file_path,
                "message": "文件修改成功"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def run_test(self, test_path: str = None) -> Dict[str, Any]:
        """
        运行测试

        Args:
            test_path: 测试文件路径(可选,默认运行所有测试)

        Returns:
            测试结果
        """
        try:
            cmd = ['pytest', '-v']
            if test_path:
                cmd.append(test_path)
            else:
                cmd.append(os.path.join(self.repo_path, 'tests'))

            result = subprocess.run(
                cmd,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=60
            )

            return {
                "success": result.returncode == 0,
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "passed": result.returncode == 0
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "测试超时"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def git_commit(self, message: str, files: List[str] = None, create_branch: bool = True,
                   branch_name: str = None) -> Dict[str, Any]:
        """
        提交代码到 Git

        Args:
            message: 提交信息
            files: 要提交的文件列表(可选,默认提交所有修改)
            create_branch: 是否创建新分支
            branch_name: 分支名称(可选,自动生成)

        Returns:
            操作结果
        """
        try:
            repo = Repo(self.repo_path)

            # 配置 git 用户信息
            with repo.config_writer() as git_config:
                git_config.set_value('user', 'name', config.GIT_USER_NAME)
                git_config.set_value('user', 'email', config.GIT_USER_EMAIL)

            # 创建新分支
            if create_branch:
                if not branch_name:
                    # 自动生成分支名
                    import time
                    branch_name = f"auto-fix/{int(time.time())}"

                # 检查分支是否已存在
                if branch_name in repo.heads:
                    repo.delete_head(branch_name, force=True)

                new_branch = repo.create_head(branch_name)
                new_branch.checkout()

            # 添加文件
            if files:
                repo.index.add(files)
            else:
                repo.git.add(A=True)

            # 提交
            commit = repo.index.commit(message)

            return {
                "success": True,
                "commit_sha": commit.hexsha,
                "branch": branch_name if create_branch else repo.active_branch.name,
                "message": message
            }
        except GitCommandError as e:
            return {
                "success": False,
                "error": f"Git 操作失败: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def parse_traceback(self, log_content: str) -> Optional[Dict[str, Any]]:
        """
        解析 Python traceback

        Args:
            log_content: 日志内容

        Returns:
            解析后的错误信息
        """
        try:
            # 查找 Traceback
            traceback_pattern = r'Traceback \(most recent call last\):(.*?)(?=\n\d{4}-\d{2}-\d{2}|\Z)'
            matches = re.findall(traceback_pattern, log_content, re.DOTALL)

            if not matches:
                return None

            # 获取最后一个 traceback
            last_traceback = matches[-1]

            # 提取文件路径和行号
            file_pattern = r'File "([^"]+)", line (\d+)'
            file_matches = re.findall(file_pattern, last_traceback)

            # 提取错误类型和消息
            error_pattern = r'(\w+Error): (.+?)(?=\n|$)'
            error_match = re.search(error_pattern, last_traceback)

            if not error_match:
                return None

            error_type = error_match.group(1)
            error_message = error_match.group(2)

            # 获取出错的文件和行号
            if file_matches:
                error_file, error_line = file_matches[-1]
            else:
                error_file, error_line = None, None

            return {
                "error_type": error_type,
                "error_message": error_message,
                "file_path": error_file,
                "line_number": int(error_line) if error_line else None,
                "full_traceback": last_traceback.strip()
            }
        except Exception as e:
            print(f"解析 traceback 失败: {e}")
            return None


# 工具定义(用于 Claude API)
TOOLS = [
    {
        "name": "read_log",
        "description": "读取服务日志文件,获取最近的错误信息",
        "input_schema": {
            "type": "object",
            "properties": {
                "lines": {
                    "type": "integer",
                    "description": "读取最后 N 行日志",
                    "default": 100
                }
            }
        }
    },
    {
        "name": "read_code",
        "description": "读取代码文件内容",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "文件路径(相对于项目根目录)"
                },
                "start_line": {
                    "type": "integer",
                    "description": "起始行号(可选)"
                },
                "end_line": {
                    "type": "integer",
                    "description": "结束行号(可选)"
                }
            },
            "required": ["file_path"]
        }
    },
    {
        "name": "modify_code",
        "description": "修改代码文件内容",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "文件路径(相对于项目根目录)"
                },
                "new_content": {
                    "type": "string",
                    "description": "新的文件内容"
                }
            },
            "required": ["file_path", "new_content"]
        }
    },
    {
        "name": "run_test",
        "description": "运行测试用例",
        "input_schema": {
            "type": "object",
            "properties": {
                "test_path": {
                    "type": "string",
                    "description": "测试文件路径(可选,默认运行所有测试)"
                }
            }
        }
    },
    {
        "name": "git_commit",
        "description": "提交代码修改到 Git 仓库",
        "input_schema": {
            "type": "object",
            "properties": {
                "message": {
                    "type": "string",
                    "description": "提交信息"
                },
                "files": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "要提交的文件列表(可选)"
                },
                "create_branch": {
                    "type": "boolean",
                    "description": "是否创建新分支",
                    "default": True
                },
                "branch_name": {
                    "type": "string",
                    "description": "分支名称(可选,自动生成)"
                }
            },
            "required": ["message"]
        }
    }
]
