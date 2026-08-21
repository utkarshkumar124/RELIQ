from typing import Dict, List
from .base import BaseTool

class ToolNotFound(Exception):
    pass

class SandboxToolRegistry:
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register_tool(self, tool: BaseTool):
        self._tools[tool.tool_name] = tool

    def get_tool(self, tool_name: str) -> BaseTool:
        if tool_name not in self._tools:
            raise ToolNotFound(f"Tool '{tool_name}' not found.")
        return self._tools[tool_name]

    def list_tools(self) -> List[str]:
        return list(self._tools.keys())

# Authoritative source of all supported tools in the Sandbox
REGISTERED_TOOL_NAMES = ["refund", "search", "database", "delete"]
