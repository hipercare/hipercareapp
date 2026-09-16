# Platform policy boundary

Production policy-as-code remains to be selected here: image-signature admission, egress allowlists, workload identity,
secret injection, environment isolation, backup retention, and deployment approvals. Policy must
fail closed and must not duplicate clinical authorization rules owned and tested by the core API.

Release policy must also verify the exact third-party service register, immutable image digests,
required notices/source offers, and recorded license approval. Container isolation alone is not a
license determination. HiperHealth belongs only in the restricted AI worker image; n8n workflows must not
install Python packages or execute HiperHealth themselves. Celery is a reviewed in-process BSD
dependency; RabbitMQ is an unmodified private service and must remain an identifier-only delivery
boundary rather than a result or clinical-content store.

M09 adds a separately testable offline `packages/operations-kit` inventory gate.
Its `readiness` command returns exit 2 and never turns source files/hashes into
release approval. Shared HTTP/session configuration checks live in the public
`ehrfire-security` package and likewise do not verify live identity or networks.
See `docs/runbooks/mvp-operations.md`; these are not deployed admission/WAF/KMS
policies, vulnerability scans, SBOM/signature verification or recovery evidence.
