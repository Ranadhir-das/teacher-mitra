"""Fail-closed settings for the approved disposable PostgreSQL test cluster."""

import os
from pathlib import Path
import stat

from django.core.exceptions import ImproperlyConfigured


CLUSTER_ROOT = Path("/private/tmp/teachermitra-phase1-postgres")
PGDATA = CLUSTER_ROOT / "pgdata"
SOCKET_DIR = CLUSTER_ROOT / "socket"
MARKER = CLUSTER_ROOT / "DISPOSABLE-TEACHERMITRA-PHASE1-TEST"
DATABASE_NAME = "teachermitra_phase1_concurrency_test"
DATABASE_USER = "teachermitra_phase1_test"
DATABASE_PORT = "55439"
APPROVAL_MARKER = "I_APPROVE_TEACHERMITRA_LOCAL_DISPOSABLE"
MARKER_CONTENT = (
    "approved local disposable PostgreSQL 14 cluster\n"
    "pgdata=pgdata\n"
    f"database={DATABASE_NAME}\n"
)


def require_environment(name, expected):
    actual = os.environ.get(name)
    if actual != expected:
        raise ImproperlyConfigured(
            f"{name} must be explicitly set to the approved disposable test target."
        )


require_environment("TEACHERMITRA_PG_TEST_APPROVED", APPROVAL_MARKER)
require_environment("TEACHERMITRA_PG_TEST_CLUSTER", str(PGDATA))
require_environment("TEACHERMITRA_PG_TEST_DATABASE", DATABASE_NAME)
require_environment("TEACHERMITRA_PG_TEST_ROLE", DATABASE_USER)
require_environment("TEACHERMITRA_PG_TEST_SOCKET", str(SOCKET_DIR))
require_environment("TEACHERMITRA_PG_TEST_PORT", DATABASE_PORT)

if "DATABASE_URL" in os.environ:
    raise ImproperlyConfigured(
        "Unset DATABASE_URL; PostgreSQL test settings select the approved target directly."
    )
if not PGDATA.is_dir() or not (PGDATA / "PG_VERSION").is_file():
    raise ImproperlyConfigured("The approved PostgreSQL cluster is not initialized.")
if (PGDATA / "PG_VERSION").read_text().strip() != "14":
    raise ImproperlyConfigured("The approved test cluster must be PostgreSQL 14.")
if not MARKER.is_file() or MARKER.read_text() != MARKER_CONTENT:
    raise ImproperlyConfigured("The disposable cluster marker is missing or invalid.")
for private_dir in (CLUSTER_ROOT, PGDATA, SOCKET_DIR):
    if not private_dir.is_dir() or stat.S_IMODE(private_dir.stat().st_mode) & 0o077:
        raise ImproperlyConfigured("The approved cluster and socket directories must be private.")

# Prevent the base development settings from reading the developer's .env.
os.environ["DJANGO_READ_DOT_ENV"] = "false"
os.environ["SECRET_KEY"] = "test-only-not-a-production-secret"
from .settings import *  # noqa: E402,F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": DATABASE_NAME,
        "USER": DATABASE_USER,
        "PASSWORD": "",
        "HOST": str(SOCKET_DIR),
        "PORT": DATABASE_PORT,
        "CONN_MAX_AGE": 0,
        "OPTIONS": {"connect_timeout": 5},
        "TEST": {"NAME": DATABASE_NAME},
    }
}

# Django invokes the runner's setup_databases() before migrations or test cases.
# The runner performs a read-only server identity check at that boundary.
TEST_RUNNER = "config.postgres_test_runner.SafePostgreSQLDiscoverRunner"
