"""Management command to sync pending/failed TeacherMitra leads to Vaani CRM."""
from django.core.management.base import BaseCommand

from apps.calls.sync import sync_pending_leads


class Command(BaseCommand):
    help = "Push due PENDING (and optionally FAILED) TeacherMitra leads to Vaani CRM."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=200, help="Max leads to sync per run (default: 200).")
        parser.add_argument("--include-failed", action="store_true", help="Also reset and retry FAILED sync rows.")

    def handle(self, *args, **options):
        result = sync_pending_leads(
            limit=max(1, options["limit"]),
            include_failed=bool(options["include_failed"]),
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Vaani sync processed={result['processed']} "
                f"synced={result['synced']} failed={result['failed']}"
            )
        )
