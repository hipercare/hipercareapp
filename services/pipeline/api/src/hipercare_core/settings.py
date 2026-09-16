from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

from django.core.exceptions import ImproperlyConfigured
from django.utils.csp import CSP
from kombu import Exchange, Queue

BASE_DIR = Path(__file__).resolve().parents[3]


def env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes"}


def env_list(name: str, default: str = "") -> list[str]:
    return [value.strip() for value in os.getenv(name, default).split(",") if value.strip()]


APP_ENV = os.getenv("HIPERCARE_ENV", "development")
DEBUG = env_bool("DJANGO_DEBUG", APP_ENV == "development")
INSECURE_DEVELOPMENT_SECRET = "development-only-not-for-shared-use"  # noqa: S105
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", INSECURE_DEVELOPMENT_SECRET)
if APP_ENV in {"staging", "production"} and SECRET_KEY == INSECURE_DEVELOPMENT_SECRET:
    raise ImproperlyConfigured("DJANGO_SECRET_KEY must come from the deployment secret store")

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,pipeline-api")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS", "http://localhost:3000")

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "ehrfire_security",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "hipercare.identity",
    "hipercare.organizations",
    "hipercare.capabilities",
    "hipercare.patients",
    "hipercare.encounters",
    "hipercare.consent",
    "hipercare.clinical",
    "hipercare.clinical_repositories",
    "hipercare.ai_assistance",
    "hipercare.jobs",
    "hipercare.pipelines",
    "hipercare.documents",
    "hipercare.integrations",
    "hipercare.audit",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "ehrfire_security.middleware.SafetyMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "hipercare.audit.middleware.CorrelationIdMiddleware",
]

ROOT_URLCONF = "hipercare_core.urls"
WSGI_APPLICATION = "hipercare_core.wsgi.application"
ASGI_APPLICATION = "hipercare_core.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]


def database_from_url(value: str) -> dict[str, object]:
    parsed = urlparse(value)
    if parsed.scheme == "sqlite":
        path = unquote(parsed.path)
        name = ":memory:" if path in {"", "/:memory:"} else path
        return {"ENGINE": "django.db.backends.sqlite3", "NAME": name}
    if parsed.scheme not in {"postgres", "postgresql"}:
        raise ImproperlyConfigured("DATABASE_URL must use postgresql:// or sqlite://")
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": unquote(parsed.path.lstrip("/")),
        "USER": unquote(parsed.username or ""),
        "PASSWORD": unquote(parsed.password or ""),
        "HOST": parsed.hostname or "localhost",
        "PORT": parsed.port or 5432,
        "CONN_MAX_AGE": 60,
        "OPTIONS": {"sslmode": os.getenv("POSTGRES_SSLMODE", "prefer")},
    }


database_url = os.getenv("HIPERCARE_DATABASE_URL")
if not database_url:
    database_user = quote(os.getenv("POSTGRES_USER", "hipercare"), safe="")
    database_password = quote(os.getenv("POSTGRES_PASSWORD", "hipercare-local-only"), safe="")
    database_host = os.getenv("POSTGRES_HOST", "postgres")
    database_port = os.getenv("POSTGRES_PORT", "5432")
    database_name = quote(os.getenv("POSTGRES_DB", "hipercare"), safe="")
    database_url = (
        f"postgresql://{database_user}:{database_password}"
        f"@{database_host}:{database_port}/{database_name}"
    )

DATABASES = {"default": database_from_url(database_url)}

redis_url = os.getenv("REDIS_URL")
CACHES = (
    {"default": {"BACKEND": "django.core.cache.backends.redis.RedisCache", "LOCATION": redis_url}}
    if redis_url
    else {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
)

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
HIPERCARE_ALLOW_SYNTHETIC_FHIR = env_bool(
    "HIPERCARE_ALLOW_SYNTHETIC_FHIR", APP_ENV in {"test", "ci"}
)
HIPERCARE_ENABLE_EXTERNAL_EHR = env_bool("HIPERCARE_ENABLE_EXTERNAL_EHR", False)
HIPERCARE_ALLOW_SYNTHETIC_WORKFLOW_ENQUEUE = env_bool(
    "HIPERCARE_ALLOW_SYNTHETIC_WORKFLOW_ENQUEUE", APP_ENV in {"test", "ci"}
)
HIPERCARE_ALLOW_SYNTHETIC_DOCUMENT_PROCESSING = env_bool(
    "HIPERCARE_ALLOW_SYNTHETIC_DOCUMENT_PROCESSING", APP_ENV in {"test", "ci"}
)

HIPERCARE_ALLOW_SYNTHETIC_PIPELINES = env_bool("HIPERCARE_ALLOW_SYNTHETIC_PIPELINES", False)

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "memory://")
if APP_ENV in {"staging", "production"} and CELERY_BROKER_URL == "memory://":
    raise ImproperlyConfigured("CELERY_BROKER_URL must come from the deployment secret store")
CELERY_RESULT_BACKEND = None
CELERY_TASK_IGNORE_RESULT = True
CELERY_TASK_STORE_ERRORS_EVEN_IF_IGNORED = False
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_ENABLE_UTC = True
CELERY_TIMEZONE = "UTC"
CELERY_TASK_DEFAULT_QUEUE = "documents"
CELERY_TASK_DEFAULT_EXCHANGE = "hipercare.tasks"
CELERY_TASK_DEFAULT_EXCHANGE_TYPE = "direct"
CELERY_TASK_DEFAULT_ROUTING_KEY = "documents"
CELERY_TASK_CREATE_MISSING_QUEUES = False
CELERY_TASK_QUEUES = (
    Queue(
        "documents",
        exchange=Exchange("hipercare.tasks", type="direct", durable=True),
        routing_key="documents",
        durable=True,
        queue_arguments={"x-queue-type": "quorum"},
    ),
    Queue(
        "ai",
        exchange=Exchange("hipercare.tasks", type="direct", durable=True),
        routing_key="ai",
        durable=True,
        queue_arguments={"x-queue-type": "quorum"},
    ),
)
CELERY_TASK_ROUTES = {
    "hipercare.pipelines.synthetic.v1": {"queue": "documents", "routing_key": "documents"},
    "hipercare.documents.extract_text.v1": {
        "queue": "documents",
        "routing_key": "documents",
    },
}
CELERY_BROKER_TRANSPORT_OPTIONS = {"confirm_publish": True}
CELERY_BROKER_CONNECTION_TIMEOUT = 5
CELERY_BROKER_HEARTBEAT = 30
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_TASK_PUBLISH_RETRY = True
CELERY_TASK_PUBLISH_RETRY_POLICY = {
    "max_retries": 3,
    "interval_start": 0,
    "interval_step": 0.5,
    "interval_max": 2,
}
CELERY_TASK_ACKS_LATE = True
CELERY_TASK_REJECT_ON_WORKER_LOST = True
CELERY_WORKER_CANCEL_LONG_RUNNING_TASKS_ON_CONNECTION_LOSS = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_WORKER_SEND_TASK_EVENTS = False
CELERY_TASK_SEND_SENT_EVENT = False
# Celery 5.6 defaults these temporary queues to non-exclusive. RabbitMQ 4.3
# rejects that deprecated queue shape; connection-scoped control and event
# queues are temporary by design and therefore explicitly exclusive.
CELERY_CONTROL_QUEUE_DURABLE = False
CELERY_CONTROL_QUEUE_EXCLUSIVE = True
CELERY_EVENT_QUEUE_DURABLE = False
CELERY_EVENT_QUEUE_EXCLUSIVE = True
CELERY_BEAT_SCHEDULE: dict[str, object] = {}

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = APP_ENV in {"staging", "production"}
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SECURE = SESSION_COOKIE_SECURE
CSRF_COOKIE_SAMESITE = "Strict"
CSRF_COOKIE_HTTPONLY = False
SECURE_SSL_REDIRECT = APP_ENV in {"staging", "production"}
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_HSTS_SECONDS = 31_536_000 if APP_ENV == "production" else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = APP_ENV == "production"
SECURE_HSTS_PRELOAD = APP_ENV == "production"
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SIGNED_COOKIE_LEGACY_SALT_FALLBACK = False
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "base-uri": [CSP.NONE],
    "connect-src": [CSP.SELF],
    "font-src": [CSP.SELF],
    "form-action": [CSP.SELF],
    "frame-ancestors": [CSP.NONE],
    "img-src": [CSP.SELF, "data:"],
    "object-src": [CSP.NONE],
    "script-src": [CSP.SELF],
    "style-src": [CSP.SELF],
}

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "hipercare.common.exceptions.safe_exception_handler",
}
SPECTACULAR_SETTINGS = {
    "TITLE": "HiPerCare Core API",
    "DESCRIPTION": "Versioned API for authorized HiPerCare clients.",
    "VERSION": "1.0.0",
    "OAS_VERSION": "3.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "POSTPROCESSING_HOOKS": [
        "drf_spectacular.hooks.postprocess_schema_enums",
        "hipercare.common.schema.infrastructure_responses",
    ],
    "ENUM_NAME_OVERRIDES": {
        "SyntheticReviewActionEnum": ["accept", "edit", "reject"],
        "SyntheticReviewStatementEnum": ["demo_unchecked", "demo_checked", "demo_rejected"],
        "SyntheticDraftStatementEnum": ["demo_unchecked"],
    },
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "minimal": {
            "format": "{asctime} {levelname} {name} correlation_id={correlation_id} {message}",
            "style": "{",
        }
    },
    "filters": {"correlation_id": {"()": "hipercare.audit.logging.CorrelationIdFilter"}},
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "minimal",
            "filters": ["correlation_id"],
        }
    },
    "root": {"handlers": ["console"], "level": os.getenv("LOG_LEVEL", "INFO")},
}

# Migration/source namespaces stay stable; credentials and sessions never cross APIs.
if os.getenv("EHRFIRE_DATABASE_URL"):
    raise ImproperlyConfigured("EHRFire database credentials must not be supplied to Pipeline")
SESSION_COOKIE_NAME = "hipercare_pipeline_sessionid"
CSRF_COOKIE_NAME = "hipercare_pipeline_csrftoken"

# Infrastructure controls only, not clinical/workload authorization.
EHRFIRE_SECURITY = {"service_id": "pipeline"}
SESSION_SAVE_EVERY_REQUEST = False
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_AGE = 900
LOGGING["filters"]["safe_http"] = {"()": "ehrfire_security.logging.SafeHTTPFilter"}
LOGGING["handlers"]["safe_http"] = {"class": "logging.StreamHandler", "filters": ["safe_http"]}
LOGGING["loggers"] = {
    name: {"handlers": ["safe_http"], "level": "WARNING", "propagate": False}
    for name in ("django.request", "django.server", "django.security")
}

# Provisional engineering ceiling, not a clinical capacity/SLO approval.
HIPERCARE_PENDING_JOB_LIMIT = 100
