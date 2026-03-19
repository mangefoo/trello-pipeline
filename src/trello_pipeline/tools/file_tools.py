import os
import subprocess
from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field


TARGET_REPO_PATH = os.getenv("TARGET_REPO_PATH", ".")


class ClaudeCodeInput(BaseModel):
    """Input for Claude Code tool."""
    prompt: str = Field(..., description="The prompt to send to Claude Code CLI")


class ClaudeCodeTool(BaseTool):
    """Delegates coding tasks to Claude Code CLI (claude -p)."""
    name: str = "claude_code"
    description: str = (
        "Send a prompt to Claude Code CLI, which can read existing code, "
        "write files, run tests, and iterate on errors in the target repository. "
        "Provide a detailed prompt describing what to implement or fix."
    )
    args_schema: Type[BaseModel] = ClaudeCodeInput

    def _run(self, prompt: str) -> str:
        result = subprocess.run(
            [
                "claude", "-p", prompt,
                "--allowedTools", "Edit,Write,Read,Bash,Glob,Grep",
            ],
            cwd=TARGET_REPO_PATH,
            capture_output=True,
            text=True,
            timeout=300,
        )
        if result.returncode != 0 and result.stderr:
            return f"Claude Code error:\n{result.stderr}\n{result.stdout}"
        return result.stdout
