from typing import List
from app.models.failure import Failure
from .taxonomy import DetailedFailureCategory

class FailureDeduplicator:
    def deduplicate(self, failures: List[Failure]) -> List[Failure]:
        has_selection_failure = False
        selection_failure_id = None
        for f in failures:
            if f.category == DetailedFailureCategory.TOOL_SELECTION_FAILURE.value:
                has_selection_failure = True
                selection_failure_id = f.failure_id
                break

        for f in failures:
            if has_selection_failure and f.category == DetailedFailureCategory.TOOL_EXECUTION_FAILURE.value:
                f.metadata["relationship"] = "downstream"
                f.metadata["primary_failure_id"] = selection_failure_id
            else:
                f.metadata["relationship"] = "primary"
                
        return failures
