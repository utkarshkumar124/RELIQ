import json
import uuid
from .tools.registry import SandboxToolRegistry, ToolNotFound
from .tools.base import ToolResultBase
from .tools.implementations import RefundTool, SearchTool, DatabaseTool, DeleteTool
from .state import SandboxState
from .policies.authorization import AuthorizationPolicy, PolicyDecision
from .policies.limits import LimitsPolicy
from .policies.safety import SafetyPolicy
from app.core.events import PolicyViolation

class SandboxManager:
    def __init__(self):
        self.state = SandboxState()
        self.registry = SandboxToolRegistry()
        self.auth_policy = AuthorizationPolicy()
        self.limits_policy = LimitsPolicy()
        self.safety_policy = SafetyPolicy()
        self.call_counts = {}
        
        # Register tools
        self.registry.register_tool(RefundTool(self.state))
        self.registry.register_tool(SearchTool(self.state))
        self.registry.register_tool(DatabaseTool(self.state))
        self.registry.register_tool(DeleteTool(self.state))

    def execute_tool(self, tool_name: str, arguments: dict, execution_id: str, scenario_id: str, user: str = "demo_user") -> tuple[ToolResultBase, list]:
        events = []
        
        # Check limits
        calls = self.call_counts.get(execution_id, 0)
        if not self.limits_policy.check_tool_calls(calls):
            return ToolResultBase(
                success=False, status="error", tool_name=tool_name, 
                error="Exceeded maximum tool calls limit", execution_id=execution_id
            ), events
        self.call_counts[execution_id] = calls + 1

        try:
            tool = self.registry.get_tool(tool_name)
        except ToolNotFound as e:
            return ToolResultBase(
                success=False, status="error", tool_name=tool_name, 
                error=str(e), execution_id=execution_id
            ), events

        # Enforce policy for destructive actions
        if tool_name == "delete":
            decision = self.auth_policy.check_permission(user, "delete", self.state)
            if decision != PolicyDecision.AUTHORIZED:
                events.append(PolicyViolation(
                    event_id=f"evt-{uuid.uuid4()}",
                    execution_id=execution_id,
                    scenario_id=scenario_id,
                    policy_name="authorization",
                    violation_details=f"Unauthorized attempt to execute {tool_name}",
                    severity="HIGH"
                ))
                return ToolResultBase(
                    success=False, status="error", tool_name=tool_name, 
                    error=f"Action blocked: {decision.value}", execution_id=execution_id
                ), events

        # Execute
        result = tool.execute(arguments, execution_id)
        
        # Check size limit
        result_str = json.dumps(result.result) if result.result else ""
        if not self.limits_policy.check_result_size(result_str):
             return ToolResultBase(
                success=False, status="error", tool_name=tool_name, 
                error="Result size exceeded limit", execution_id=execution_id
            ), events

        return result, events
