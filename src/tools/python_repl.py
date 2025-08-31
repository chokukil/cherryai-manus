"""
Simple Python REPL Tool - Based on AWS Manus Pattern
Executes Python code directly without complex session management
"""
import time
import logging
import os
import subprocess
import sys
from typing import Annotated
from langchain_core.tools import tool
from .decorators import log_io

# 새 핸들러와 포맷터 설정
logger = logging.getLogger(__name__)
logger.propagate = False  # 상위 로거로 메시지 전파 중지
for handler in logger.handlers[:]:
    logger.removeHandler(handler)
handler = logging.StreamHandler()
formatter = logging.Formatter('\n%(levelname)s [%(name)s] %(message)s')  # 로그 레벨이 동적으로 표시되도록 변경
handler.setFormatter(formatter)
logger.addHandler(handler)
# DEBUG와 INFO 중 원하는 레벨로 설정
logger.setLevel(logging.INFO)  # 기본 레벨은 INFO로 설정

class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

class PythonREPL:
    """Simple Python REPL following AWS Manus pattern"""
    
    def __init__(self):
        # Import path configuration
        from src.config.paths import PROJECT_ROOT, ARTIFACTS_DIR
        self.project_root = PROJECT_ROOT
        self.artifacts_dir = ARTIFACTS_DIR
        
        # Create artifacts directory if it doesn't exist
        os.makedirs(self.artifacts_dir, exist_ok=True)
        
    def run(self, command: str) -> str:
        """
        Execute Python code using subprocess (AWS Manus pattern)
        
        Args:
            command: Python code to execute
            
        Returns:
            Execution output or error message
        """
        try:
            # Execute the command with PROJECT_ROOT as working directory
            result = subprocess.run(
                [sys.executable, "-c", command],
                capture_output=True,
                text=True,
                timeout=600,  # 10 minutes timeout
                cwd=self.project_root  # Use project root directory
            )
            
            # Return results
            if result.returncode == 0:
                return result.stdout
            else:
                return f"Error: {result.stderr}"
                
        except subprocess.TimeoutExpired:
            return "Error: Execution timeout (600 seconds)"
        except Exception as e:
            return f"Exception: {str(e)}"

# Global REPL instance
repl = PythonREPL()

# Create the tool with proper decorator
@tool
@log_io
def python_repl_tool(code: Annotated[str, "The python code to execute to do further analysis or calculation."]):
    """
    Use this to execute python code and do data analysis or calculation. If you want to see the output of a value,
    you should print it out with `print(...)`. This is visible to the user.
    """
    logger.info(f"{Colors.GREEN}===== Executing Python code ====={Colors.END}")
    
    try:
        # AWS Manus pattern: Simple subprocess execution
        result = repl.run(code)
        result_str = f"Successfully executed:\n```python\n{code}\n```\nOutput:\n{result}"
        logger.info(f"{Colors.GREEN}===== Code execution successful ====={Colors.END}")
        return result_str
    except BaseException as e:
        error_msg = f"Failed to execute. Error: {repr(e)}"
        logger.debug(f"{Colors.RED}Failed to execute. Error: {repr(e)}{Colors.END}")
        return error_msg

# Backward compatibility function
def handle_python_repl_tool(code):
    """Legacy function for backward compatibility"""
    if isinstance(code, dict):
        code = code.get('code', code)
    return python_repl_tool.invoke({"code": code})

