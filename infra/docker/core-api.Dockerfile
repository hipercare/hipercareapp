FROM ghcr.io/astral-sh/uv:0.12.13 AS uv
FROM python:3.14-slim

COPY --from=uv /uv /uvx /bin/
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src
WORKDIR /app

COPY services/core-api/pyproject.toml ./pyproject.toml
COPY services/core-api/src ./src
RUN uv pip install --system --no-cache .
COPY services/core-api/manage.py ./manage.py

RUN useradd --system --uid 10001 --home /nonexistent --shell /usr/sbin/nologin hipercare \
    && chown -R hipercare:hipercare /app
USER 10001
EXPOSE 8000
CMD ["gunicorn", "hipercare_core.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-"]
