"""
Tool runner for executing external tools via subprocess
Handles execution, error handling, and output capture
"""

import subprocess
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ToolResult:
    """Result from tool execution"""
    tool_name: str
    command: List[str]
    stdout: str
    stderr: str
    returncode: int
    success: bool

    def as_json(self) -> Optional[Dict[str, Any]]:
        """Parse stdout as JSON if possible"""
        try:
            return json.loads(self.stdout)
        except json.JSONDecodeError:
            return None


class ToolRunner:
    """Orchestrates execution of external tools"""

    def __init__(self, timeout: int = 300):
        self.timeout = timeout

    def run(
        self,
        tool_name: str,
        command: List[str],
        capture_output: bool = True,
        check: bool = False,
    ) -> ToolResult:
        """
        Execute a tool command
        
        Args:
            tool_name: Name of the tool for logging
            command: Command and arguments as list
            capture_output: Capture stdout/stderr
            check: Raise on non-zero exit
            
        Returns:
            ToolResult with execution details
        """
        logger.info(f"Running {tool_name}: {' '.join(command)}")

        try:
            result = subprocess.run(
                command,
                capture_output=capture_output,
                text=True,
                timeout=self.timeout,
            )

            success = result.returncode == 0
            if check and not success:
                logger.error(f"{tool_name} failed with code {result.returncode}")
                logger.error(f"stderr: {result.stderr}")

            return ToolResult(
                tool_name=tool_name,
                command=command,
                stdout=result.stdout or "",
                stderr=result.stderr or "",
                returncode=result.returncode,
                success=success,
            )

        except subprocess.TimeoutExpired:
            logger.error(f"{tool_name} timed out after {self.timeout}s")
            return ToolResult(
                tool_name=tool_name,
                command=command,
                stdout="",
                stderr=f"Tool timed out after {self.timeout}s",
                returncode=-1,
                success=False,
            )
        except FileNotFoundError:
            logger.error(f"{tool_name} executable not found in PATH")
            return ToolResult(
                tool_name=tool_name,
                command=command,
                stdout="",
                stderr=f"Executable not found: {command[0]}",
                returncode=-1,
                success=False,
            )
        except Exception as e:
            logger.error(f"Error running {tool_name}: {e}")
            return ToolResult(
                tool_name=tool_name,
                command=command,
                stdout="",
                stderr=str(e),
                returncode=-1,
                success=False,
            )

    def check_tool_installed(self, tool_name: str) -> bool:
        """Check if a tool is available in PATH"""
        result = self.run(tool_name, [tool_name, "--version"], capture_output=True)
        return result.success
