# Platform policy boundary

Future policy-as-code belongs here: image-signature admission, egress allowlists, workload identity,
secret injection, environment isolation, backup retention, and deployment approvals. Policy must
fail closed and must not duplicate clinical authorization rules owned and tested by the core API.

Release policy must also verify the exact third-party service register, immutable image digests,
required notices/source offers, and recorded license approval. Container isolation alone is not a
license determination. HiperHealth belongs only in the restricted AI worker image; n8n workflows must not
install Python packages or execute HiperHealth themselves. Celery is a reviewed in-process BSD
dependency; RabbitMQ is an unmodified private service and must remain an identifier-only delivery
boundary rather than a result or clinical-content store.
