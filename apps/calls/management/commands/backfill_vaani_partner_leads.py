"""One-time backfill command to push existing TeacherMitra partner leads to Vaani CRM."""
from datetime import datetime
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.calls.models import VaaniLeadSync
from apps.calls.sync import enqueue_leads_batch_for_vaani_sync, sync_leads_batch
from apps.leads.models import Lead


class Command(BaseCommand):
    help = "Backfill existing TeacherMitra partner leads into Vaani CRM via Website Integration batch sync."

    def add_arguments(self, parser):
        parser.add_argument("--partner-id", type=int, default=None, help="Limit backfill to a specific Partner ID.")
        parser.add_argument("--since", type=str, default=None, help="Only leads created on/after YYYY-MM-DD.")
        parser.add_argument("--limit", type=int, default=500, help="Max unsynced leads to backfill (default: 500).")
        parser.add_argument("--dry-run", action="store_true", help="Preview matching leads without pushing to Vaani.")

    def handle(self, *args, **options):
        qs = Lead.objects.filter(is_active=True, partner_id__isnull=False)
        if options["partner_id"]:
            qs = qs.filter(partner_id=options["partner_id"])
        if options["since"]:
            try:
                dt = datetime.strptime(options["since"], "%Y-%m-%d")
                aware = timezone.make_aware(dt, timezone.get_current_timezone())
                qs = qs.filter(created_at__gte=aware)
            except ValueError as exc:
                raise CommandError("Use --since YYYY-MM-DD format.") from exc

        already_synced_ids = VaaniLeadSync.objects.filter(
            sync_status__in=[VaaniLeadSync.SyncStatus.SYNCED, VaaniLeadSync.SyncStatus.DUPLICATE_LINKED]
        ).values_list("lead_id", flat=True)
        qs = qs.exclude(pk__in=already_synced_ids).order_by("created_at", "pk")

        lead_ids = list(qs.values_list("pk", flat=True)[: max(1, options["limit"])])
        if options["dry_run"]:
            self.stdout.write(self.style.WARNING(f"[DRY RUN] Would backfill {len(lead_ids)} partner lead(s) to Vaani."))
            return

        if not lead_ids:
            self.stdout.write(self.style.SUCCESS("No unsynced partner leads found."))
            return

        enqueue_leads_batch_for_vaani_sync(lead_ids, dispatch=False)
        result = sync_leads_batch(lead_ids)
        self.stdout.write(
            self.style.SUCCESS(
                f"Backfill complete: processed={result['processed']} "
                f"synced={result['synced']} failed={result['failed']}"
            )
        )
