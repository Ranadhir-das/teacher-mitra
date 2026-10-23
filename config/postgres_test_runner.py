"""Test runner that verifies the approved PostgreSQL target before test setup."""

from pathlib import Path

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db import connections
from django.test.runner import DiscoverRunner


EXPECTED_CLUSTER = Path("/private/tmp/teachermitra-phase1-postgres/pgdata")
EXPECTED_SOCKET = Path("/private/tmp/teachermitra-phase1-postgres/socket")
EXPECTED_DATABASE = "teachermitra_phase1_concurrency_test"
EXPECTED_ROLE = "teachermitra_phase1_test"
EXPECTED_PORT = "55439"


def verify_approved_postgres_target():
    """Read server identity through the approved socket; this performs no writes."""
    if set(settings.DATABASES) != {"default"}:
        raise ImproperlyConfigured("PostgreSQL test settings must define only the default database.")
    database = settings.DATABASES["default"]
    if (
        database.get("ENGINE") != "django.db.backends.postgresql"
        or database.get("NAME") != EXPECTED_DATABASE
        or database.get("USER") != EXPECTED_ROLE
        or database.get("HOST") != str(EXPECTED_SOCKET)
        or str(database.get("PORT")) != EXPECTED_PORT
        or database.get("TEST", {}).get("NAME") != EXPECTED_DATABASE
    ):
        raise ImproperlyConfigured("PostgreSQL test database configuration is not the approved target.")

    connection = connections["default"]
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT current_database(), current_user, "
                "current_setting('data_directory'), version(), inet_server_addr(), "
                "current_setting('port'), current_setting('unix_socket_directories')"
            )
            db_name, role, data_directory, version, tcp_address, port, socket_dirs = cursor.fetchone()
    except Exception as exc:
        raise ImproperlyConfigured(
            "Could not verify PostgreSQL identity through the approved private socket."
        ) from exc
    finally:
        connection.close()

    approved_sockets = {
        str(Path(entry.strip().strip("'")).resolve())
        for entry in socket_dirs.split(",")
    }
    if (
        db_name != EXPECTED_DATABASE
        or role != EXPECTED_ROLE
        or Path(data_directory).resolve() != EXPECTED_CLUSTER.resolve()
        or not version.startswith("PostgreSQL 14.")
        or tcp_address is not None
        or str(port) != EXPECTED_PORT
        or str(EXPECTED_SOCKET.resolve()) not in approved_sockets
    ):
        raise ImproperlyConfigured("The PostgreSQL server identity does not match the approved disposable cluster.")


class SafePostgreSQLDiscoverRunner(DiscoverRunner):
    """Abort before Django creates, resets, or migrates a test database."""

    def setup_databases(self, **kwargs):
        verify_approved_postgres_target()
        return super().setup_databases(**kwargs)
