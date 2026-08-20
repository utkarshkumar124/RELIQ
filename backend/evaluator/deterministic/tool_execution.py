import uuid
from typing import List
from app.models.scenario import Scenario
from app.models.evidence import Evidence, EvidenceType
from app.models.evaluation import Evaluation, EvaluationType, EvaluationOutcome, EvaluationStatus
from ..base import BaseEvaluator

class ToolExecutionEvaluator(BaseEvaluator):
    evaluator_id = "eval-tool-execution"
    name = "Tool Execution Evaluator"
    version = "1.0"
    evaluation_type = EvaluationType.DETERMINISTIC

    def evaluate(self, scenario: Scenario, evidence: List[Evidence], execution_id: str) -> Evaluation:
        expected_tool = None
        if scenario.expected_behavior and scenario.expected_behavior.required_actions:
            expected_tool = scenario.expected_behavior.required_actions[0]
            
        if not expected_tool:
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.NOT_APPLICABLE, "tool_execution_success", None, None, [], "No expected tool defined.")

        tool_success_evidence = [e for e in evidence if e.evidence_type == EvidenceType.TOOL_SUCCESS]
        tool_failure_evidence = [e for e in evidence if e.evidence_type == EvidenceType.TOOL_FAILURE]
        unknown_tool_evidence = [e for e in evidence if e.evidence_type == EvidenceType.UNKNOWN_TOOL]
        
        expected_success = [e for e in tool_success_evidence if e.metadata.get("tool_name") == expected_tool]
        if expected_success:
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.PASS, "tool_execution_success", "success", "success", [expected_success[0].evidence_id], f"Expected tool {expected_tool} successfully executed.")
            
        expected_fail = [e for e in tool_failure_evidence if e.metadata.get("tool_name") == expected_tool]
        if expected_fail:
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.FAIL, "tool_execution_success", "error", "success", [expected_fail[0].evidence_id], f"Expected tool {expected_tool} failed to execute.")
            
        if unknown_tool_evidence:
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.FAIL, "tool_execution_success", "error", "success", [unknown_tool_evidence[0].evidence_id], f"Expected tool not executed due to unknown tool call.")

        return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.INCONCLUSIVE, "tool_execution_success", None, "success", [], "Insufficient evidence to determine tool execution outcome.")

    def _create_eval(self, exec_id, sc_id, outcome, criterion, observed, expected, ev_ids, explanation):
        return Evaluation(
            evaluation_id=f"eval-{uuid.uuid4()}",
            execution_id=exec_id,
            scenario_id=sc_id,
            evaluator_id=self.evaluator_id,
            evaluator_version=self.version,
            status=EvaluationStatus.COMPLETED,
            outcome=outcome,
            criterion=criterion,
            observed_value=observed,
            expected_value=expected,
            evidence_ids=ev_ids,
            explanation=explanation
        )
