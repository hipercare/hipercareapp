from ehrfire_api.settings_test import *  # noqa: F403
from ehrfire_api.settings_test import INSTALLED_APPS as PUBLIC_APPS

INSTALLED_APPS = [*PUBLIC_APPS, "ehrfire_access"]
APP_ENV = "test"
