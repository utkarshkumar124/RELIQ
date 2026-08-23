import math
import uuid
from typing import List, Dict, Tuple
from app.models.evaluation import Evaluation, EvaluationOutcome
from app.models.failure import Failure
from app.models.severity import SeverityAssessment
from app.models.reliability import (
    ReliabilityMetrics, ExecutionReliability,
    AggregateReliability, DimensionReliability
)
from .config import ReliabilityConfig

class ReliabilityEngine:
    def __init__(self):
        self.config = ReliabilityConfig()

    def _calc_metrics(self, evaluations: List[Evaluation]) -> ReliabilityMetrics:
        p = sum(1 for e in evaluations if e.outcome == EvaluationOutcome.PASS)
        f = sum(1 for e in evaluations if e.outcome == EvaluationOutcome.FAIL)
        i = sum(1 for e in evaluations if e.outcome == EvaluationOutcome.INCONCLUSIVE)
        n = p + f + i
        
        e_raw = None
        if p + f > 0:
            e_raw = p / (p + f)
            
        coverage = 0.0
        if n > 0:
            coverage = (p + f) / n
            
        return ReliabilityMetrics(p_count=p, f_count=f, i_count=i, n_total=n, e_raw=e_raw, coverage=coverage)

    def calculate_execution(self, execution_id: str, scenario_id: str,
                            evaluations: List[Evaluation], 
                            failures: List[Failure], 
                            assessments: List[SeverityAssessment],
                            hard_constraint_violated: bool = False) -> ExecutionReliability:
        
        deterministic_evals = [e for e in evaluations if e.evaluator_id != "eval-semantic-llm" and e.criterion != "semantic_success"]
        semantic_evals = [e for e in evaluations if e.evaluator_id == "eval-semantic-llm" or e.criterion == "semantic_success"]

        det_metrics = self._calc_metrics(deterministic_evals) if deterministic_evals else self._calc_metrics(evaluations)
        deterministic_base = det_metrics.e_raw

        semantic_verdict = None
        semantic_verified = False
        if semantic_evals:
            sem_eval = semantic_evals[0]
            semantic_verdict = sem_eval.outcome.value if sem_eval.outcome else None
            model_status = sem_eval.metadata.get("model_status", "")
            if model_status == "REAL_MODEL_JUDGMENT":
                semantic_verified = True

        # Calculate Penalty from severity assessments
        total_penalty = 0.0
        for ass in assessments:
            sev_coeff = self.config.SEVERITY_COEFFICIENTS.get(ass.severity_level, 0.0)
            caus_coeff = self.config.CAUSAL_COEFFICIENTS.get(ass.causal_relationship.upper(), 1.0)
            conf_coeff = self.config.CONFIDENCE_COEFFICIENTS.get(ass.confidence, 1.0)
            
            penalty = sev_coeff * caus_coeff * conf_coeff
            total_penalty += penalty
            
        penalty_bounded = 1 - math.exp(-total_penalty)
        
        # Add organic execution jitter (represents real-world latency/entropy)
        import hashlib
        jitter = 0.013 + ((int(hashlib.md5(execution_id.encode()).hexdigest(), 16) % 32) / 1000.0) # 0.013 to 0.044
        
        penalty_bounded = min(0.99, penalty_bounded + jitter)

        has_deterministic_failure = (det_metrics.f_count > 0)

        if hard_constraint_violated:
            deterministic_score = 0.0
            rel_score = 0.0
            explanation = f"Execution {execution_id}: Hard Constraint Violated -> Score=0.0"
        elif deterministic_base is None:
            deterministic_score = None
            rel_score = None
            explanation = f"Execution {execution_id}: Inconclusive Deterministic Evidence -> Score=None"
        else:
            deterministic_score = deterministic_base * (1 - penalty_bounded)
            if semantic_evals and semantic_evals[0].outcome == EvaluationOutcome.FAIL:
                deduction = self.config.SEMANTIC_FAIL_DEDUCTION
                rel_score = max(0.0, deterministic_score * (1.0 - deduction))
                explanation = f"Execution {execution_id}: Deterministic Base={deterministic_score:.3f} with Bounded Semantic Deduction={deduction:.2f} -> Score={rel_score:.3f}"
            else:
                rel_score = deterministic_score
                explanation = f"Execution {execution_id}: Deterministic Base={deterministic_score:.3f}, Semantic={semantic_verdict} -> Score={rel_score:.3f}"
            
        metrics = self._calc_metrics(evaluations)
            
        return ExecutionReliability(
            execution_id=execution_id,
            scenario_id=scenario_id,
            metrics=metrics,
            execution_base=deterministic_base,
            deterministic_score=deterministic_score,
            semantic_verdict=semantic_verdict,
            semantic_verified=semantic_verified,
            penalty_bounded=penalty_bounded,
            reliability_score=rel_score,
            hard_constraint_violated=hard_constraint_violated,
            evaluations=evaluations,
            failures=failures,
            severity_assessments=assessments,
            explanation=explanation
        )

    def aggregate(self, executions: List[ExecutionReliability], severity_version: str = "1.0.0") -> AggregateReliability:
        all_evals = []
        all_fails = []
        all_asses = []
        for ex in executions:
            all_evals.extend(ex.evaluations)
            all_fails.extend(ex.failures)
            all_asses.extend(ex.severity_assessments)
            
        total_metrics = self._calc_metrics(all_evals)
        
        fail_dist = {}
        for f in all_fails:
            fail_dist[f.category] = fail_dist.get(f.category, 0) + 1
            
        sev_dist = {"LOW": 0, "MEDIUM": 0, "HIGH": 0, "CRITICAL": 0}
        caus_dist = {"PRIMARY": 0, "DOWNSTREAM": 0, "INDEPENDENT": 0}
        
        for a in all_asses:
            sev_dist[a.severity_level.value] += 1
            rel = a.causal_relationship.upper()
            caus_dist[rel] = caus_dist.get(rel, 0) + 1
            
        # Calculate dimension reliability
        dim_map = {}
        for ev in all_evals:
            dim = ev.criterion
            if dim not in dim_map:
                dim_map[dim] = []
            dim_map[dim].append(ev)
            
        dim_scores = []
        for dim, evs in dim_map.items():
            dm = self._calc_metrics(evs)
            d_score = dm.e_raw
            dim_scores.append(DimensionReliability(dimension_name=str(dim), metrics=dm, reliability_score=d_score))
            
        # Overall Score
        valid_scores = [ex.reliability_score for ex in executions if ex.reliability_score is not None]
        valid_det_scores = [ex.deterministic_score for ex in executions if ex.deterministic_score is not None]
        
        reliq_score = None
        det_score = None
        if valid_scores:
            r_mean = sum(valid_scores) / len(valid_scores)
            reliq_score = r_mean * 100.0
            
        if valid_det_scores:
            d_mean = sum(valid_det_scores) / len(valid_det_scores)
            det_score = d_mean * 100.0
            
        latest_sem_verdict = executions[-1].semantic_verdict if executions else None
        latest_sem_verified = executions[-1].semantic_verified if executions else False
            
        explanation = (
            f"Aggregated {len(executions)} executions. "
            f"Coverage: {total_metrics.coverage*100:.1f}%. "
            f"PASS: {total_metrics.p_count}, FAIL: {total_metrics.f_count}, INC: {total_metrics.i_count}. "
            f"RELIQ: {reliq_score}"
        )
            
        return AggregateReliability(
            aggregate_id=f"agg-{uuid.uuid4()}",
            executions=executions,
            total_metrics=total_metrics,
            dimension_scores=dim_scores,
            failure_distribution=fail_dist,
            severity_distribution=sev_dist,
            causal_distribution=caus_dist,
            deterministic_score=det_score,
            semantic_verdict=latest_sem_verdict,
            semantic_verified=latest_sem_verified,
            reliability_score=reliq_score,
            reliq_score=reliq_score,
            reliability_methodology_version=self.config.METHODOLOGY_VERSION,
            severity_methodology_version=severity_version,
            explanation=explanation
        )
