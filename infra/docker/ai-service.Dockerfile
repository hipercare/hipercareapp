FROM ghcr.io/astral-sh/uv:0.12.13 AS uv
FROM python:3.14-slim

COPY --from=uv /uv /uvx /bin/
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src
WORKDIR /app

# HiperHealth extraction runs here, not in n8n. Keep native tools inside this
# isolated service image and do not expose them as general workflow commands.
RUN apt-get update \
    && apt-get install --no-install-recommends --yes libmagic1 tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

COPY services/ai-service/pyproject.toml ./pyproject.toml
COPY services/ai-service/src ./src
RUN uv pip install --system --no-cache .

RUN useradd --system --uid 10001 --home /nonexistent --shell /usr/sbin/nologin hipercare \
    && chown -R hipercare:hipercare /app
USER 10001
EXPOSE 8001
CMD ["uvicorn", "hipercare_ai.main:app", "--host", "0.0.0.0", "--port", "8001", "--no-access-log"]
