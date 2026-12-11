FROM ghcr.io/astral-sh/uv:0.13.14 AS uv
FROM python:3.14-slim

COPY --from=uv /uv /uvx /bin/
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src
WORKDIR /app

COPY services/pipeline/api/pyproject.toml ./pyproject.toml
COPY services/pipeline/api/src ./src
# Only the independent wire client crosses this boundary, never chart ORM apps.
COPY projects/ehrfire/packages/client /build/ehrfire-client
COPY packages/pipeline-sdk /build/pipeline-sdk
COPY projects/ehrfire/packages/security /build/ehrfire-security
RUN uv pip install --no-sources --system --no-cache /build/ehrfire-client /build/pipeline-sdk /build/ehrfire-security .
COPY services/pipeline/api/manage.py ./manage.py

RUN useradd --system --uid 10001 --home /nonexistent --shell /usr/sbin/nologin hipercare \
    && chown -R hipercare:hipercare /app
USER 10001
EXPOSE 8000
CMD ["gunicorn", "hipercare_core.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "/dev/null"]
