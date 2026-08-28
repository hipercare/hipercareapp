# Local development runbook

1. Use synthetic data only.
2. Run `scripts/bootstrap-dev.sh` to create ignored local configuration and install dependencies.
3. Review the generated file and keep `AI_MODEL_CALLS_ENABLED` and
   `AI_HIPERHEALTH_EXECUTION_ENABLED` false. Keep `HIPERCARE_ENABLE_EXTERNAL_EHR` false. Do not
   enable synthetic workflow enqueue outside test/CI or populate stage, pipeline, use-case, or
   adapter allowlists merely to make a test pass.
   `HIPERCARE_ALLOW_SYNTHETIC_DOCUMENT_PROCESSING=true` enables only the
   deterministic no-content Celery smoke path. RabbitMQ and the document worker
   remain private. Do not place patient data, document contents, prompts, or
   credentials in a task message.
4. Run `scripts/bootstrap-dev.sh --start`.
5. Check `http://localhost:3000/api/v1/health/` and use Sugar for logs and lifecycle operations.
   Optional Flower diagnostics may be started explicitly and are loopback-only:
   `sugar --profile development compose up --services flower`. It displays task
   identifiers, is not persistent, and must never be exposed or used with real
   health data.
6. Stop with `sugar --profile development compose down`.

Do not use `down -v` during ordinary development. If an upgrade fails, inspect logs and repair the
migration. Delete volumes only after explicit confirmation that all stored synthetic data may be
discarded.

The synthetic FHIR repository and transport are enabled only by test/CI settings. Local development
must not present either as a production Connected-mode adapter. Create an organization deployment
configuration only with synthetic users/data and an exact foundation country pack; remember that
capability visibility is not clinical authorization.

Run `scripts/test-integration.sh` to exercise the synthetic task through a real
RabbitMQ container and Celery worker. The command destroys only the isolated
test volumes that it created. It waits for the worker to answer its targeted
health probe before publishing and prints worker, broker, and queue diagnostics
before cleanup if the smoke path fails. Celery eager-mode tests do not replace
this smoke path.
