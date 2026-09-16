import os

from .settings import *  # noqa: F403
from .settings import EHRFIRE_SECURITY as BASE_SECURITY
from .settings import database_from_url

HIPERCARE_ALLOW_SYNTHETIC_FHIR = True
HIPERCARE_ALLOW_SYNTHETIC_WORKFLOW_ENQUEUE = True
HIPERCARE_ALLOW_SYNTHETIC_DOCUMENT_PROCESSING = True

CELERY_BROKER_URL = "memory://"
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

DATABASES = {
    "default": database_from_url(os.environ["HIPERCARE_TEST_DATABASE_URL"])
    if os.getenv("HIPERCARE_TEST_DATABASE_URL")
    else {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}
}
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.PBKDF2PasswordHasher"]

# Rate algorithms are tested separately; fixture requests share process/IP keys.
EHRFIRE_SECURITY = {**BASE_SECURITY, "rate_limit_enabled": False}
