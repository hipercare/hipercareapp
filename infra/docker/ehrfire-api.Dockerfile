FROM ghcr.io/astral-sh/uv:0.13.14 AS uv
FROM python:3.14-slim AS build
COPY --from=uv /uv /uvx /bin/
WORKDIR /build
# Build only backend packages; no UI or Pipeline source. Tests remain in this stage.
COPY projects/ehrfire/packages/fhir-r5 ./fhir-r5
COPY projects/ehrfire/packages/ehrfire-core ./ehrfire-core
COPY projects/ehrfire/apps/api ./ehrfire-api
COPY projects/ehrfire/packages/security ./ehrfire-security
COPY extensions/ehrfire_access ./ehrfire-access
COPY extensions/hipercare_access_policies ./hipercare-access-policies
COPY services/ehrfire ./hipercare-ehrfire
RUN uv venv /opt/venv && uv pip install --no-sources --python /opt/venv/bin/python --no-cache /build/fhir-r5 /build/ehrfire-core /build/ehrfire-security /build/ehrfire-api /build/ehrfire-access /build/hipercare-access-policies /build/hipercare-ehrfire

FROM python:3.14-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/opt/venv/bin:$PATH"
WORKDIR /app
# Only installed distributions enter the runtime, never the test-only permit backend.
COPY --from=build /opt/venv /opt/venv
COPY services/ehrfire/manage.py ./manage.py
RUN useradd --system --uid 10001 --home /nonexistent --shell /usr/sbin/nologin hipercare
USER 10001
EXPOSE 8000
CMD ["gunicorn", "hipercare_ehrfire.wsgi:application", "--bind", "0.0.0.0:8000", "--access-logfile", "/dev/null"]
