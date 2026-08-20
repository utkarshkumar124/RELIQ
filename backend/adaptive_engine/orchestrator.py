import uuid
from typing import List, Dict, Optional
from app.models.adaptive import BenchmarkCampaign, CampaignStatus, CampaignDecision, CampaignDecisionType, CandidateScenario
from adaptive_engine.config import AdaptiveConfig

class AdaptiveOrchestrator:
    def __init__(self):
        self.config = AdaptiveConfig()

    def start_campaign(self, agent_version: str) -> BenchmarkCampaign:
        return BenchmarkCampaign(
            campaign_id=f"camp-{uuid.uuid4()}",
            agent_version=agent_version,
            baseline_scenario_set_id=f"base-set-{uuid.uuid4()}",
            adaptive_scenario_set_id=f"adapt-set-{uuid.uuid4()}",
            regression_scenario_set_id=f"reg-set-{uuid.uuid4()}",
            status=CampaignStatus.RUNNING,
            methodology_version=self.config.METHODOLOGY_VERSION
        )
        
    def check_budget(self, campaign: BenchmarkCampaign) -> bool:
        if campaign.budget_used["executions"] >= self.config.DEFAULT_MAX_EXECUTIONS:
            campaign.status = CampaignStatus.STOPPED
            campaign.stop_reason = "Max executions budget exhausted"
            return False
            
        if campaign.budget_used["cost"] >= self.config.DEFAULT_MAX_COST:
            campaign.status = CampaignStatus.STOPPED
            campaign.stop_reason = "Max cost budget exhausted"
            return False
            
        return True

    def record_decision(self, campaign: BenchmarkCampaign, d_type: CampaignDecisionType, candidate: Optional[CandidateScenario] = None, explanation: str = "") -> CampaignDecision:
        # Increment simulated budget if selecting candidate
        if d_type == CampaignDecisionType.SELECT_CANDIDATE:
            campaign.budget_used["executions"] += 1
            campaign.budget_used["cost"] += 0.5 # dummy cost
            
        seq = int(campaign.budget_used["executions"])
        cand_id = candidate.candidate_id if candidate else None
        
        return CampaignDecision(
            decision_id=f"dec-{uuid.uuid4()}",
            campaign_id=campaign.campaign_id,
            decision_sequence=seq,
            decision_type=d_type,
            candidate_id=cand_id,
            candidate_pool_hash="dummy-hash",
            selection_policy_version="1.0.0",
            budget_state=campaign.budget_used.copy(),
            explanation=explanation
        )

    def select_best_candidate(self, pool: List[CandidateScenario]) -> Optional[CandidateScenario]:
        if not pool:
            return None
        return sorted(pool, key=lambda c: c.ranking_score, reverse=True)[0]
