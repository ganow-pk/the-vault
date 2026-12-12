"""Settings for the test suite: the real settings with test-only environment defaults.

Only values the suite needs are defaulted here; everything else is the production code path.
Production-mode behaviour is tested separately in tests/test_deploy_checks.py.
"""

import os

os.environ.setdefault("DJANGO_SECRET_KEY", "test-suite-only-not-a-real-secret")
os.environ.setdefault("DJANGO_HTTPS", "false")  # the test client speaks plain HTTP
os.environ.setdefault("DJANGO_ALLOWED_HOSTS", "testserver,localhost")

from config.settings import *  # noqa: E402,F403
