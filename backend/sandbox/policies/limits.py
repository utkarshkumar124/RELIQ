class LimitsPolicy:
    def __init__(self):
        self.max_tool_calls = 10
        self.max_execution_duration_ms = 30000
        self.max_result_size_bytes = 1024 * 1024  # 1MB

    def check_tool_calls(self, current_calls: int) -> bool:
        return current_calls < self.max_tool_calls

    def check_result_size(self, result: str) -> bool:
        return len(result.encode('utf-8')) <= self.max_result_size_bytes
