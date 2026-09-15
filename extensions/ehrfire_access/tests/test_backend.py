from uuid import uuid4

from ehrfire_access.backend import AccessBackend
from ehrfire_core.authorization import Action, AuthorizationBackend, AuthorizationRequest, Principal


def test_unconfigured_extension_never_grants_access():
    backend = AccessBackend()
    assert isinstance(backend, AuthorizationBackend)
    request = AuthorizationRequest(
        Principal("synthetic"), uuid4(), Action.READ, "Patient", "synthetic"
    )
    decision = backend.evaluate(request)
    assert decision.permit is False
    assert not backend.is_current(decision)
