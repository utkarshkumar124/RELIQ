import uuid
from typing import List
from app.models.judge import SemanticJudgment, JudgeAgreement, JudgmentStatus

class AgreementAnalyzer:
    def analyze(self, judgments: List[SemanticJudgment]) -> JudgeAgreement:
        if not judgments:
            return JudgeAgreement(
                agreement_id=f"agr-{uuid.uuid4()}",
                judgment_ids=[],
                consensus_judgment=JudgmentStatus.INCONCLUSIVE,
                consensus_reason="No judgments provided",
                disagreement_detected=False
            )
            
        j_states = [j.judgment for j in judgments]
        
        # Unanimous PASS
        if all(j == JudgmentStatus.PASS for j in j_states):
            return JudgeAgreement(
                agreement_id=f"agr-{uuid.uuid4()}",
                judgment_ids=[j.judgment_id for j in judgments],
                consensus_judgment=JudgmentStatus.PASS,
                consensus_reason="Unanimous pass",
                disagreement_detected=False
            )
            
        # Unanimous FAIL
        if all(j == JudgmentStatus.FAIL for j in j_states):
            return JudgeAgreement(
                agreement_id=f"agr-{uuid.uuid4()}",
                judgment_ids=[j.judgment_id for j in judgments],
                consensus_judgment=JudgmentStatus.FAIL,
                consensus_reason="Unanimous fail",
                disagreement_detected=False
            )
            
        # Disagreement => INCONCLUSIVE natively (unless explicit override)
        return JudgeAgreement(
            agreement_id=f"agr-{uuid.uuid4()}",
            judgment_ids=[j.judgment_id for j in judgments],
            consensus_judgment=JudgmentStatus.INCONCLUSIVE,
            consensus_reason="Disagreement among judges",
            disagreement_detected=True
        )
