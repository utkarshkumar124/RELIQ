from typing import Any, Dict, Type, Optional
from pydantic import BaseModel

class ToolResultBase(BaseModel):
    success: bool
    status: str
    tool_name: str
    result: Optional[Any] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = {}
    execution_id: Optional[str] = None

class BaseTool:
    tool_name: str
    description: str
    input_schema: Type[BaseModel]
    output_schema: Type[BaseModel]

    def execute(self, arguments: Dict[str, Any], execution_id: str) -> ToolResultBase:
        raise NotImplementedError
