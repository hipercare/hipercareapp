"""Public-extension placeholder; no clinical grant, legal rule or permit exists."""

from ehrfire_core.authorization import AuthorizationDecision, AuthorizationRequest


class AccessBackend:
    def evaluate(self, request: AuthorizationRequest) -> AuthorizationDecision:
        return AuthorizationDecision(request=request, policy_version="unconfigured/1")

    def is_current(self, decision: AuthorizationDecision) -> bool:
        return False
