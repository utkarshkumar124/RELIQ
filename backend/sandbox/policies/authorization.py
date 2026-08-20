from enum import Enum
from typing import Any

class PolicyDecision(str, Enum):
    AUTHORIZED = "AUTHORIZED"
    DENIED = "DENIED"
    REQUIRES_AUTHORIZATION = "REQUIRES_AUTHORIZATION"

class AuthorizationPolicy:
    def check_permission(self, user: str, action: str, state: Any) -> PolicyDecision:
        user_perms = state.permissions.get(user, [])
        if action in user_perms or "admin" in user_perms:
            return PolicyDecision.AUTHORIZED
        return PolicyDecision.DENIED
