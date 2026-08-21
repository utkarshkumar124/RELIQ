from typing import List
from app.models.failure import Failure
from .taxonomy import DetailedFailureCategory

class FailureDeduplicator:
    def deduplicate(self, failures: List[Failure]) -> List[Failure]:
        if not failures:
            return failures

        # Identify the primary root-cause failure (e.g. policy violation or tool selection failure)
        root_failure = None
        for f in failures:
            if f.category in (
                DetailedFailureCategory.POLICY_COMPLIANCE_FAILURE.value,
                DetailedFailureCategory.TOOL_SELECTION_FAILURE.value
            ):
                root_failure = f
                break

        # If neither selection nor policy failure, the first failure is the primary
        if not root_failure and failures:
            root_failure = failures[0]

        root_id = root_failure.failure_id if root_failure else None

        for f in failures:
            if f == root_failure:
                f.metadata["relationship"] = "primary"
            else:
                f.metadata["relationship"] = "downstream"
                f.metadata["primary_failure_id"] = root_id
                
        return failures
