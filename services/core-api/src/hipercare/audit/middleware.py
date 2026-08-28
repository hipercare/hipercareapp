import uuid
from collections.abc import Callable

from django.http import HttpRequest, HttpResponse

from .context import correlation_id, set_correlation_id


class CorrelationIdMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        supplied = request.headers.get("X-Correlation-ID", "")
        try:
            value = str(uuid.UUID(supplied))
        except ValueError, AttributeError:
            value = str(uuid.uuid4())
        token = set_correlation_id(value)
        try:
            response = self.get_response(request)
            response.headers["X-Correlation-ID"] = value
            return response
        finally:
            correlation_id.reset(token)
