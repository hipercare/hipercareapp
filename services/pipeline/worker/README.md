# HiPerCare AI worker

This package is the restricted, non-HTTP execution boundary for pinned
HiperHealth and any future approved model adapter. It owns a minimal Celery
application and the dedicated `ai` queue; it does not initialize Django,
expose a listener, use a Celery result backend, or register a clinical task.

HiperHealth execution and model calls default off. A future task must accept
only opaque job, tenant, correlation, and dispatch identifiers, load an
authorized immutable snapshot through an explicitly reviewed data boundary,
and write only validated reviewable draft/job state. It may never mutate or
approve the authoritative chart.
