"""Thin private composition; public EHRFire owns chart/domain/REST implementation."""

import os

from django.core.exceptions import ImproperlyConfigured
from ehrfire_api.settings import *  # noqa: F403
from ehrfire_api.settings import INSTALLED_APPS as PUBLIC_APPS

INSTALLED_APPS = [*PUBLIC_APPS, "ehrfire_access", "hipercare_access_policies"]
EHRFIRE_AUTHORIZATION_BACKEND = os.getenv(
    "EHRFIRE_AUTHORIZATION_BACKEND", "ehrfire_access.backend.AccessBackend"
)
if not os.getenv("EHRFIRE_DATABASE_URL"):
    raise ImproperlyConfigured("Private EHRFire requires its own EHRFIRE_DATABASE_URL")
if os.getenv("HIPERCARE_DATABASE_URL"):
    raise ImproperlyConfigured("Pipeline database credentials must not be supplied to EHRFire")
