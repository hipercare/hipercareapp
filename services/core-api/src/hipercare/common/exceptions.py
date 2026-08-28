from typing import Any

from rest_framework.response import Response
from rest_framework.views import exception_handler


def safe_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    response = exception_handler(exc, context)
    if response is not None and response.status_code >= 500:
        response.data = {"detail": "Internal service error"}
    return response
