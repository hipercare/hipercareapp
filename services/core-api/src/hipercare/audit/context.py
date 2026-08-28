from contextvars import ContextVar, Token

correlation_id: ContextVar[str] = ContextVar("correlation_id", default="-")


def set_correlation_id(value: str) -> Token[str]:
    return correlation_id.set(value)
