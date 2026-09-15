from .settings import *  # noqa: F403

HIPERCARE_ALLOW_SYNTHETIC_FHIR = True
HIPERCARE_ALLOW_SYNTHETIC_WORKFLOW_ENQUEUE = True
HIPERCARE_ALLOW_SYNTHETIC_DOCUMENT_PROCESSING = True

CELERY_BROKER_URL = "memory://"
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.PBKDF2PasswordHasher"]
