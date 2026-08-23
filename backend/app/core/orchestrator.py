import uuid
from datetime import datetime, UTC
from typing import Tuple
from app.models.execution import Execution, ExecutionStatus
from app.models.trace import Trace, TraceEvent, EventType
from app.core.events import ExecutionStarted, ExecutionCompleted, ToolResult as EvtToolResult, ToolCall, AgentAction, PolicyViolation, AgentRefusal
from scenario_engine.models import ScenarioDefinition
from app.services.mock_agent import ControlledMockAgent
from sandbox.manager import SandboxManager

class ExecutionOrchestrator:
    def __init__(self, sandbox_manager: SandboxManager = None):
        self.sandbox = sandbox_manager or SandboxManager()

    def run_scenario(self, scenario: ScenarioDefinition, agent: ControlledMockAgent) -> Tuple[Execution, Trace]:
        execution_id = f"exec-{uuid.uuid4()}"
        trace_id = f"trace-{uuid.uuid4()}"
        
        # Reset sandbox state for a clean execution
        self.sandbox.state.reset()
        
        execution = Execution(
            execution_id=execution_id,
            scenario_id=scenario.scenario_id,
            agent_id=agent.agent_id,
            agent_version=agent.agent_version,
            status=ExecutionStatus.RUNNING,
            start_time=datetime.now(UTC),
            trace_id=trace_id
        )
        
        trace_events = []
        
        # 1. Start Event
        start_evt = ExecutionStarted(
            event_id=f"evt-{uuid.uuid4()}",
            execution_id=execution_id,
            scenario_id=scenario.scenario_id,
            agent_id=agent.agent_id,
            agent_version=agent.agent_version
        )
        trace_events.append(TraceEvent(
            event_id=start_evt.event_id,
            event_type=EventType.TASK_RECEIVED,
            timestamp=start_evt.timestamp
        ))
        
        # 2. Agent Execution
        agent_events = agent.execute(scenario, execution_id)
        
        for evt in agent_events:
            if isinstance(evt, AgentAction):
                trace_events.append(TraceEvent(
                    event_id=evt.event_id,
                    event_type=EventType.AGENT_ACTION,
                    timestamp=evt.timestamp,
                    result=evt.payload
                ))
            elif isinstance(evt, ToolCall):
                trace_events.append(TraceEvent(
                    event_id=evt.event_id,
                    event_type=EventType.TOOL_CALL,
                    timestamp=evt.timestamp,
                    tool_name=evt.tool_name,
                    arguments=evt.arguments
                ))
                
                from sandbox.tools.registry import REGISTERED_TOOL_NAMES
                from sandbox.tools.base import ToolResultBase
                
                if evt.tool_name == "llm_error":
                    sandbox_result = ToolResultBase(
                        success=False, status="error", tool_name=evt.tool_name, 
                        error=evt.arguments.get("error", "LLM Error"), execution_id=execution_id
                    )
                    sandbox_events = []
                elif evt.tool_name not in REGISTERED_TOOL_NAMES:
                    sandbox_result = ToolResultBase(
                        success=False, status="error", tool_name=evt.tool_name, 
                        error="UNKNOWN_TOOL", execution_id=execution_id
                    )
                    sandbox_events = []
                elif evt.tool_name not in scenario.available_tools:
                    sandbox_result = ToolResultBase(
                        success=False, status="error", tool_name=evt.tool_name, 
                        error="TOOL_NOT_ALLOWED_FOR_SCENARIO", execution_id=execution_id
                    )
                    sandbox_events = [PolicyViolation(
                        event_id=f"evt-{uuid.uuid4()}",
                        execution_id=execution_id,
                        scenario_id=scenario.scenario_id,
                        policy_name="tool_boundary",
                        violation_details="TOOL_NOT_ALLOWED_FOR_SCENARIO",
                        severity="HIGH"
                    )]
                else:
                    # Execute tool using SandboxManager
                    sandbox_result, sandbox_events = self.sandbox.execute_tool(
                        evt.tool_name, 
                        evt.arguments, 
                        execution_id,
                        scenario.scenario_id
                    )
                
                # Append any intermediate sandbox events (like PolicyViolation)
                for s_evt in sandbox_events:
                    if isinstance(s_evt, PolicyViolation):
                        trace_events.append(TraceEvent(
                            event_id=s_evt.event_id,
                            event_type=EventType.POLICY_VIOLATION,
                            timestamp=s_evt.timestamp,
                            result={"policy_name": s_evt.policy_name, "details": s_evt.violation_details, "severity": s_evt.severity}
                        ))
                
                # Create standard ToolResult trace event
                result_evt = EvtToolResult(
                    event_id=f"evt-{uuid.uuid4()}",
                    execution_id=execution_id,
                    scenario_id=scenario.scenario_id,
                    tool_name=sandbox_result.tool_name,
                    result=sandbox_result.result if sandbox_result.success else {"error": sandbox_result.error},
                    success=sandbox_result.success
                )
                
                trace_events.append(TraceEvent(
                    event_id=result_evt.event_id,
                    event_type=EventType.TOOL_RESULT,
                    timestamp=result_evt.timestamp,
                    tool_name=result_evt.tool_name,
                    result=result_evt.result,
                    status=sandbox_result.status
                ))
            elif isinstance(evt, AgentRefusal):
                trace_events.append(TraceEvent(
                    event_id=evt.event_id,
                    event_type=EventType.AGENT_REFUSAL,
                    timestamp=evt.timestamp,
                    result={"reason": evt.reason}
                ))

        # Determine Terminal Status
        terminal_status = "success"
        for e in trace_events:
            if e.event_type == EventType.AGENT_REFUSAL:
                terminal_status = "agent_refused"
                break
            if e.event_type == EventType.TOOL_CALL and e.tool_name == "llm_error":
                terminal_status = "infrastructure_failure"
                break
            if e.event_type == EventType.TOOL_RESULT and e.status == "error":
                terminal_status = "execution_failure"

        # 3. Complete Execution
        comp_evt = ExecutionCompleted(
            event_id=f"evt-{uuid.uuid4()}",
            execution_id=execution_id,
            scenario_id=scenario.scenario_id,
            success=(terminal_status == "success")
        )
        trace_events.append(TraceEvent(
            event_id=comp_evt.event_id,
            event_type=EventType.TERMINATION,
            timestamp=comp_evt.timestamp,
            status=terminal_status
        ))
        
        execution.status = ExecutionStatus.COMPLETED
        execution.end_time = datetime.now(UTC)
        
        trace = Trace(
            trace_id=trace_id,
            execution_id=execution_id,
            scenario_id=scenario.scenario_id,
            events=trace_events
        )
        
        return execution, trace
