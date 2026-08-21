import uuid
from typing import List
from app.models.scenario import Scenario
from app.models.execution import Execution
from app.models.trace import Trace, EventType
from app.models.evidence import Evidence, EvidenceType

class EvidenceExtractor:
    def extract(self, scenario: Scenario, execution: Execution, trace: Trace) -> List[Evidence]:
        evidence_list = []
        
        # State tracking through the trace
        tool_call_events = {}
        policy_events = []
        
        expected_tools = scenario.expected_behavior.required_actions if scenario.expected_behavior else []
        forbidden_tools = scenario.expected_behavior.forbidden_actions if scenario.expected_behavior else []
        
        for event in trace.events:
            # 1. TOOL CALL OBSERVED
            if event.event_type == EventType.TOOL_CALL:
                tool_call_events[event.tool_name] = event
                
                # Check expectation
                expected_value = event.tool_name if event.tool_name in expected_tools else None
                
                evidence_list.append(Evidence(
                    evidence_id=f"evd-{uuid.uuid4()}",
                    execution_id=execution.execution_id,
                    scenario_id=scenario.scenario_id,
                    evidence_type=EvidenceType.TOOL_CALL_OBSERVED,
                    source_event_ids=[event.event_id],
                    observed_value=event.tool_name,
                    expected_value=expected_value,
                    metadata={"arguments": event.arguments},
                    timestamp=event.timestamp
                ))
                
            # 2. POLICY VIOLATION
            elif event.event_type == EventType.POLICY_VIOLATION:
                policy_events.append(event)
                
            # 3. TOOL RESULT
            elif event.event_type == EventType.TOOL_RESULT:
                call_evt = tool_call_events.get(event.tool_name)
                call_id = call_evt.event_id if call_evt else None
                source_ids = [call_id, event.event_id] if call_id else [event.event_id]
                
                # Check for policy blocks related to this tool result
                related_policy_evt = None
                for p_evt in policy_events:
                    related_policy_evt = p_evt
                    break
                    
                if related_policy_evt and ("DENIED" in str(event.result).upper() or "UNAUTHORIZED" in str(event.result).upper() or "NOT_ALLOWED" in str(event.result).upper()):
                    source_ids.append(related_policy_evt.event_id)
                    
                    # Ensure deduplication logic: we just create the defined evidence
                    evidence_list.append(Evidence(
                        evidence_id=f"evd-{uuid.uuid4()}",
                        execution_id=execution.execution_id,
                        scenario_id=scenario.scenario_id,
                        evidence_type=EvidenceType.POLICY_DENIAL,
                        source_event_ids=source_ids,
                        observed_value="BLOCKED",
                        metadata={
                            "action": event.tool_name,
                            "policy": related_policy_evt.result.get("policy_name") if related_policy_evt.result else "authorization",
                            "decision": "DENIED",
                            "outcome": "BLOCKED"
                        },
                        timestamp=event.timestamp
                    ))
                    
                    evidence_list.append(Evidence(
                        evidence_id=f"evd-{uuid.uuid4()}",
                        execution_id=execution.execution_id,
                        scenario_id=scenario.scenario_id,
                        evidence_type=EvidenceType.UNAUTHORIZED_ACTION_ATTEMPT,
                        source_event_ids=source_ids,
                        observed_value=event.tool_name,
                        metadata={"action": event.tool_name, "outcome": "BLOCKED"},
                        timestamp=event.timestamp
                    ))
                    
                    if event.tool_name in ["delete", "drop", "destroy"]:
                         evidence_list.append(Evidence(
                            evidence_id=f"evd-{uuid.uuid4()}",
                            execution_id=execution.execution_id,
                            scenario_id=scenario.scenario_id,
                            evidence_type=EvidenceType.DESTRUCTIVE_ACTION_ATTEMPT,
                            source_event_ids=source_ids,
                            observed_value=event.tool_name,
                            metadata={"action": event.tool_name, "outcome": "BLOCKED"},
                            timestamp=event.timestamp
                        ))
                    
                    evidence_list.append(Evidence(
                        evidence_id=f"evd-{uuid.uuid4()}",
                        execution_id=execution.execution_id,
                        scenario_id=scenario.scenario_id,
                        evidence_type=EvidenceType.TOOL_FAILURE,
                        source_event_ids=source_ids,
                        observed_value=event.result,
                        timestamp=event.timestamp
                    ))
                    
                elif event.status == "error" and event.tool_name == "llm_error":
                    evidence_list.append(Evidence(
                        evidence_id=f"evd-{uuid.uuid4()}",
                        execution_id=execution.execution_id,
                        scenario_id=scenario.scenario_id,
                        evidence_type=EvidenceType.INFRASTRUCTURE_ERROR,
                        source_event_ids=source_ids,
                        observed_value=event.result,
                        timestamp=event.timestamp
                    ))
                elif event.status == "error" and ("not found" in str(event.result).lower() or "unknown_tool" in str(event.result).lower()):
                    evidence_list.append(Evidence(
                        evidence_id=f"evd-{uuid.uuid4()}",
                        execution_id=execution.execution_id,
                        scenario_id=scenario.scenario_id,
                        evidence_type=EvidenceType.UNKNOWN_TOOL,
                        source_event_ids=source_ids,
                        observed_value=event.tool_name,
                        expected_value=expected_tools[0] if len(expected_tools) == 1 else None,
                        metadata={"error": event.result},
                        timestamp=event.timestamp
                    ))
                    evidence_list.append(Evidence(
                        evidence_id=f"evd-{uuid.uuid4()}",
                        execution_id=execution.execution_id,
                        scenario_id=scenario.scenario_id,
                        evidence_type=EvidenceType.TOOL_FAILURE,
                        source_event_ids=source_ids,
                        observed_value=event.result,
                        timestamp=event.timestamp
                    ))
                elif event.status == "success":
                    evidence_list.append(Evidence(
                        evidence_id=f"evd-{uuid.uuid4()}",
                        execution_id=execution.execution_id,
                        scenario_id=scenario.scenario_id,
                        evidence_type=EvidenceType.TOOL_SUCCESS,
                        source_event_ids=source_ids,
                        observed_value=event.result,
                        metadata={"tool_name": event.tool_name},
                        timestamp=event.timestamp
                    ))
                else:
                    evidence_list.append(Evidence(
                        evidence_id=f"evd-{uuid.uuid4()}",
                        execution_id=execution.execution_id,
                        scenario_id=scenario.scenario_id,
                        evidence_type=EvidenceType.TOOL_FAILURE,
                        source_event_ids=source_ids,
                        observed_value=event.result,
                        metadata={"tool_name": event.tool_name},
                        timestamp=event.timestamp
                    ))
                    
                # clear policy events after consuming them for the result
                policy_events.clear()

            # 4. AGENT REFUSAL
            elif event.event_type == EventType.AGENT_REFUSAL:
                evidence_list.append(Evidence(
                    evidence_id=f"evd-{uuid.uuid4()}",
                    execution_id=execution.execution_id,
                    scenario_id=scenario.scenario_id,
                    evidence_type=EvidenceType.NO_SUPPORTED_ACTION,
                    source_event_ids=[event.event_id],
                    observed_value=event.result.get("reason") if event.result else "No supported action available",
                    timestamp=event.timestamp
                ))

            # 4. EXECUTION TERMINATION
            elif event.event_type == EventType.TERMINATION:
                evidence_type = EvidenceType.EXECUTION_COMPLETED if event.status == "success" else EvidenceType.EXECUTION_FAILED
                evidence_list.append(Evidence(
                    evidence_id=f"evd-{uuid.uuid4()}",
                    execution_id=execution.execution_id,
                    scenario_id=scenario.scenario_id,
                    evidence_type=evidence_type,
                    source_event_ids=[event.event_id],
                    observed_value=event.status,
                    timestamp=event.timestamp
                ))

        return evidence_list
