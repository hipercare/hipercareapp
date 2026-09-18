FROM ghcr.io/astral-sh/uv:0.12.16 AS uv
FROM python:3.14-slim

COPY --from=uv /uv /uvx /bin/
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

# Native extraction dependencies stay in the restricted worker image and are
# never exposed as general commands to the web process or workflow tooling.
RUN apt-get update \
    && apt-get install --no-install-recommends --yes libmagic1 tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

COPY services/pipeline/worker /build/pipeline-worker
RUN uv pip install --system --no-cache /build/pipeline-worker

RUN useradd --system --uid 10001 --home /nonexistent --shell /usr/sbin/nologin hipercare \
    && chown -R hipercare:hipercare /app
USER 10001

CMD ["celery", "-A", "hipercare_ai_worker.celery_app", "worker", "--queues=ai", "--hostname=ai@%h", "--concurrency=1", "--loglevel=INFO"]
