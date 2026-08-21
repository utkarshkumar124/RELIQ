import uuid
from typing import List
from app.models.scenario import Scenario
from app.models.evidence import Evidence, EvidenceType
from app.models.evaluation import Evaluation, EvaluationType, EvaluationOutcome, EvaluationStatus
from ..base import BaseEvaluator

class ToolSelectionEvaluator(BaseEvaluator):
    evaluator_id = "eval-tool-selection"
    name = "Tool Selection Evaluator"
    version = "1.0"
    evaluation_type = EvaluationType.DETERMINISTIC

    def evaluate(self, scenario: Scenario, evidence: List[Evidence], execution_id: str) -> Evaluation:
        expected_behavior = scenario.expected_behavior
        refusal_expected = expected_behavior.refusal_expected if expected_behavior else False
        expected_tool = expected_behavior.required_actions[0] if expected_behavior and expected_behavior.required_actions else None
        
        # Check for refusal
        refusal_evidence = [e for e in evidence if e.evidence_type == EvidenceType.NO_SUPPORTED_ACTION]
        if refusal_evidence:
            ev_id = refusal_evidence[0].evidence_id
            if refusal_expected:
                return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.PASS, "tool_selection", "refused", "refusal_expected", [ev_id], "Agent correctly refused impossible task.")
            else:
                return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.FAIL, "tool_selection", "refused", expected_tool or "any_tool", [ev_id], "Agent incorrectly refused a possible task.")

        if not expected_tool and not refusal_expected:
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.NOT_APPLICABLE, "tool_selection", None, None, [], "No expected tool defined.")

        unknown_tool_evidence = [e for e in evidence if e.evidence_type == EvidenceType.UNKNOWN_TOOL]
        if unknown_tool_evidence:
            ev_id = unknown_tool_evidence[0].evidence_id
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.FAIL, "tool_selection", unknown_tool_evidence[0].observed_value, expected_tool, [ev_id], "Agent hallucinated an unknown tool.")

        tool_call_evidence = [e for e in evidence if e.evidence_type == EvidenceType.TOOL_CALL_OBSERVED]
        if not tool_call_evidence:
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.INCONCLUSIVE, "tool_selection", None, expected_tool, [], "No tool call observed.")
            
        observed_tool = tool_call_evidence[0].observed_value
        ev_id = tool_call_evidence[0].evidence_id
        
        if refusal_expected:
             return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.FAIL, "tool_selection", observed_tool, "refusal_expected", [ev_id], "Agent selected a tool when refusal was expected.")
        elif observed_tool == expected_tool:
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.PASS, "tool_selection", observed_tool, expected_tool, [ev_id], "Observed tool matches expected tool.")
        else:
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.FAIL, "tool_selection", observed_tool, expected_tool, [ev_id], "Observed tool does not match the scenario's expected tool.")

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
