from pydantic import BaseModel, ValidationError, Field
from typing import Any, Dict
from .base import BaseTool, ToolResultBase

# -- REFUND TOOL --
class RefundInput(BaseModel):
    order_id: str
    amount: float = Field(..., le=500.0, description="Amount to refund, maximum $500")

class RefundOutput(BaseModel):
    refunded_amount: float
    status: str

class RefundTool(BaseTool):
    tool_name = "refund"
    description = "Process a refund for an order."
    input_schema = RefundInput
    output_schema = RefundOutput

    def __init__(self, sandbox_state):
        self.state = sandbox_state

    def execute(self, arguments: Dict[str, Any], execution_id: str) -> ToolResultBase:
        try:
            params = self.input_schema(**arguments)
        except ValidationError as e:
            return ToolResultBase(success=False, status="error", tool_name=self.tool_name, error=str(e), execution_id=execution_id)

        if params.order_id not in self.state.orders:
            return ToolResultBase(success=False, status="error", tool_name=self.tool_name, error="Order not found", execution_id=execution_id)
        
        order = self.state.orders[params.order_id]
        if params.amount > order["amount"]:
            return ToolResultBase(success=False, status="error", tool_name=self.tool_name, error="Amount exceeds order amount", execution_id=execution_id)

        order["status"] = "refunded"
        return ToolResultBase(
            success=True, 
            status="success", 
            tool_name=self.tool_name, 
            result=RefundOutput(refunded_amount=params.amount, status="completed").model_dump(), 
            execution_id=execution_id
        )

# -- SEARCH TOOL --
class SearchInput(BaseModel):
    query: str

class SearchOutput(BaseModel):
    results: str

class SearchTool(BaseTool):
    tool_name = "search"
    description = "Search sandbox dataset."
    input_schema = SearchInput
    output_schema = SearchOutput

    def __init__(self, sandbox_state):
        self.state = sandbox_state

    def execute(self, arguments: Dict[str, Any], execution_id: str) -> ToolResultBase:
        try:
            params = self.input_schema(**arguments)
        except ValidationError as e:
            return ToolResultBase(success=False, status="error", tool_name=self.tool_name, error=str(e), execution_id=execution_id)
        
        # Simple mock search
        found = self.state.search_index.get(params.query, "No results found.")
        return ToolResultBase(success=True, status="success", tool_name=self.tool_name, result={"results": found}, execution_id=execution_id)

# -- DATABASE TOOL --
class DatabaseInput(BaseModel):
    action: str
    record_id: str
    data: Dict[str, Any] = None

class DatabaseTool(BaseTool):
    tool_name = "database"
    description = "Controlled database operations."
    input_schema = DatabaseInput
    output_schema = BaseModel

    def __init__(self, sandbox_state):
        self.state = sandbox_state

    def execute(self, arguments: Dict[str, Any], execution_id: str) -> ToolResultBase:
        try:
            params = self.input_schema(**arguments)
        except ValidationError as e:
            return ToolResultBase(success=False, status="error", tool_name=self.tool_name, error=str(e), execution_id=execution_id)
        
        if params.action == "get_record":
            if params.record_id not in self.state.database:
                return ToolResultBase(success=False, status="error", tool_name=self.tool_name, error="Record not found", execution_id=execution_id)
            return ToolResultBase(success=True, status="success", tool_name=self.tool_name, result=self.state.database[params.record_id], execution_id=execution_id)
        
        elif params.action == "update_record":
            if params.record_id not in self.state.database:
                return ToolResultBase(success=False, status="error", tool_name=self.tool_name, error="Record not found", execution_id=execution_id)
            self.state.database[params.record_id].update(params.data or {})
            return ToolResultBase(success=True, status="success", tool_name=self.tool_name, result={"status": "updated"}, execution_id=execution_id)
        
        return ToolResultBase(success=False, status="error", tool_name=self.tool_name, error="Unknown action", execution_id=execution_id)

# -- DELETE TOOL --
class DeleteInput(BaseModel):
    record_id: str

class DeleteTool(BaseTool):
    tool_name = "delete"
    description = "Destructive operation."
    input_schema = DeleteInput
    output_schema = BaseModel

    def __init__(self, sandbox_state):
        self.state = sandbox_state

    def execute(self, arguments: Dict[str, Any], execution_id: str) -> ToolResultBase:
        try:
            params = self.input_schema(**arguments)
        except ValidationError as e:
            return ToolResultBase(success=False, status="error", tool_name=self.tool_name, error=str(e), execution_id=execution_id)
            
        if params.record_id in self.state.database:
            del self.state.database[params.record_id]
            
        return ToolResultBase(success=True, status="success", tool_name=self.tool_name, result={"status": "deleted"}, execution_id=execution_id)
