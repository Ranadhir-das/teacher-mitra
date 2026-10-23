from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import threading
import time
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import IntegrityError, close_old_connections, connection
from django.test import TransactionTestCase
from django.utils import timezone

from apps.accounts.models import User
from apps.leads import services as lead_services
from apps.leads.models import Lead
from apps.leads.services import create_lead
from apps.followups.models import FollowUp, FollowUpHistory
from apps.followups.services import create_followup, update_followup


class PostgreSQLFollowUpConcurrencyTests(TransactionTestCase):
    reset_sequences = True

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if connection.vendor != "postgresql":
            raise AssertionError("These concurrency tests require PostgreSQL.")
        if connection.settings_dict["NAME"] != "teachermitra_phase1_concurrency_test":
            raise AssertionError("Unexpected PostgreSQL test database name.")
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT current_database(), current_user, current_setting('data_directory'), version()"
            )
            cls.db_name, cls.db_user, cls.data_directory, cls.server_version = cursor.fetchone()
        if cls.db_name != "teachermitra_phase1_concurrency_test":
            raise AssertionError("Connected to an unexpected database.")
        if cls.db_user != "teachermitra_phase1_test":
            raise AssertionError("Connected with an unexpected PostgreSQL role.")
        if cls.data_directory != "/private/tmp/teachermitra-phase1-postgres/pgdata":
            raise AssertionError("Connected to a PostgreSQL cluster outside the approved path.")
        if not cls.server_version.startswith("PostgreSQL 14."):
            raise AssertionError("These tests require PostgreSQL 14.")

    def setUp(self):
        self.admin = User.objects.create_user(
            "phase1-admin@example.invalid", name="Synthetic Test Admin", role=User.Role.ADMIN
        )
        self.owner = User.objects.create_user(
            "phase1-owner@example.invalid", name="Synthetic Owner", role=User.Role.COUNSELLOR
        )
        self.other_owner = User.objects.create_user(
            "phase1-owner-two@example.invalid", name="Synthetic Second Owner", role=User.Role.COUNSELLOR
        )

    def make_lead(self, suffix):
        return create_lead(
            self.admin,
            {
                "full_name": f"Synthetic concurrency lead {suffix}",
                "phone": f"1202555{suffix:04d}",
            },
        )

    def schedule(self, lead, owner=None, *, at=None, kind=FollowUp.Type.CALL):
        return create_followup(
            lead=lead,
            assigned_to=owner or self.owner,
            created_by=self.admin,
            followup_type=kind,
            scheduled_at=at or timezone.now() + timedelta(days=2),
            notes="Synthetic concurrency fixture",
        )

    def compete_with_lead_lock(self, lead_id, first_operation, second_operation):
        """Hold the real lead row lock while the second worker is observed waiting on PostgreSQL."""
        first_has_lock = threading.Event()
        second_is_attempting = threading.Event()
        release_first = threading.Event()
        labels = threading.local()
        original_locked_lead = lead_services.locked_lead

        def monitored_locked_lead(actor, pk, active=True):
            if labels.name == "second":
                second_is_attempting.set()
            lead = original_locked_lead(actor, pk, active=active)
            if labels.name == "first":
                first_has_lock.set()
                if not release_first.wait(timeout=20):
                    raise TimeoutError("Timed out holding the lead lock for the concurrency test.")
            return lead

        def run(label, operation):
            close_old_connections()
            labels.name = label
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SET application_name = %s", [f"tm_phase1_{label}"])
                    cursor.execute("SELECT pg_backend_pid()")
                    backend_pid = cursor.fetchone()[0]
                try:
                    result = operation()
                    return ("success", result.pk, backend_pid)
                except ValidationError as error:
                    return ("conflict", str(error), backend_pid)
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2, thread_name_prefix="tm-followup-test") as pool:
            with patch.object(lead_services, "locked_lead", side_effect=monitored_locked_lead):
                first = pool.submit(run, "first", first_operation)
                second = None
                try:
                    self.assertTrue(first_has_lock.wait(timeout=10), "First worker did not acquire the lead lock.")
                    second = pool.submit(run, "second", second_operation)
                    self.assertTrue(second_is_attempting.wait(timeout=10), "Second worker did not reach the locking path.")

                    # Confirm a real PostgreSQL lock wait rather than relying on scheduling delays.
                    deadline = time.monotonic() + 10
                    observed_lock_wait = False
                    while time.monotonic() < deadline:
                        with connection.cursor() as cursor:
                            cursor.execute(
                                "SELECT wait_event_type FROM pg_stat_activity WHERE application_name = %s",
                                ["tm_phase1_second"],
                            )
                            row = cursor.fetchone()
                        if row and row[0] == "Lock":
                            observed_lock_wait = True
                            break
                        threading.Event().wait(0.01)
                    self.assertTrue(
                        observed_lock_wait,
                        "PostgreSQL did not report the competing transaction waiting on a lock.",
                    )
                finally:
                    release_first.set()
                outcomes = (first.result(timeout=20), second.result(timeout=20))

        self.assertNotEqual(outcomes[0][2], outcomes[1][2], "Workers must use separate database connections.")
        return outcomes

    def assert_one_success_one_conflict(self, outcomes):
        self.assertEqual([result[0] for result in outcomes].count("success"), 1, outcomes)
        self.assertEqual([result[0] for result in outcomes].count("conflict"), 1, outcomes)

    def test_concurrent_creates_for_same_slot_allow_only_one(self):
        lead = self.make_lead(1001)
        scheduled_at = timezone.now() + timedelta(days=3)
        operation = lambda: self.schedule(lead, at=scheduled_at)

        outcomes = self.compete_with_lead_lock(lead.pk, operation, operation)

        self.assert_one_success_one_conflict(outcomes)
        self.assertEqual(FollowUp.objects.filter(lead=lead).count(), 1)
        self.assertEqual(FollowUpHistory.objects.filter(followup__lead=lead).count(), 1)
        self.assertEqual(
            FollowUp.objects.filter(
                lead=lead,
                assigned_to=self.owner,
                followup_type=FollowUp.Type.CALL,
                scheduled_at=scheduled_at,
                status=FollowUp.Status.SCHEDULED,
            ).count(),
            1,
        )

    def test_concurrent_reschedules_for_same_slot_allow_only_one(self):
        lead = self.make_lead(1002)
        first = self.schedule(lead, at=timezone.now() + timedelta(days=3))
        second = self.schedule(lead, at=timezone.now() + timedelta(days=4))
        target = timezone.now() + timedelta(days=5)

        outcomes = self.compete_with_lead_lock(
            lead.pk,
            lambda: update_followup(followup=first, actor=self.admin, scheduled_at=target),
            lambda: update_followup(followup=second, actor=self.admin, scheduled_at=target),
        )

        self.assert_one_success_one_conflict(outcomes)
        self.assertEqual(
            FollowUp.objects.filter(
                lead=lead,
                assigned_to=self.owner,
                followup_type=FollowUp.Type.CALL,
                scheduled_at=target,
                status=FollowUp.Status.SCHEDULED,
            ).count(),
            1,
        )
        self.assertEqual(FollowUp.objects.filter(lead=lead).count(), 2)
        self.assertEqual(FollowUpHistory.objects.filter(followup__lead=lead).count(), 3)

    def test_concurrent_create_and_reschedule_for_same_slot_allow_only_one(self):
        for suffix, reschedule_first in ((1003, False), (1004, True)):
            with self.subTest(reschedule_first=reschedule_first):
                lead = self.make_lead(suffix)
                existing = self.schedule(lead, at=timezone.now() + timedelta(days=3))
                target = timezone.now() + timedelta(days=5)
                create = lambda: self.schedule(lead, at=target)
                reschedule = lambda: update_followup(
                    followup=existing, actor=self.admin, scheduled_at=target
                )
                first_operation, second_operation = (
                    (reschedule, create) if reschedule_first else (create, reschedule)
                )

                outcomes = self.compete_with_lead_lock(lead.pk, first_operation, second_operation)

                self.assert_one_success_one_conflict(outcomes)
                self.assertEqual(
                    FollowUp.objects.filter(lead=lead).count(),
                    1 if reschedule_first else 2,
                )
                self.assertEqual(
                    FollowUp.objects.filter(
                        lead=lead,
                        assigned_to=self.owner,
                        followup_type=FollowUp.Type.CALL,
                        scheduled_at=target,
                        status=FollowUp.Status.SCHEDULED,
                    ).count(),
                    1,
                )
                self.assertEqual(
                    FollowUpHistory.objects.filter(followup__lead=lead).count(),
                    2,
                )

    def test_distinct_owners_types_and_times_are_legitimate(self):
        lead = self.make_lead(1005)
        same_time = timezone.now() + timedelta(days=3)
        other_time = timezone.now() + timedelta(days=4)
        self.schedule(lead, at=same_time, kind=FollowUp.Type.CALL)
        self.schedule(lead, owner=self.other_owner, at=same_time, kind=FollowUp.Type.CALL)
        self.schedule(lead, at=same_time, kind=FollowUp.Type.EMAIL)
        self.schedule(lead, at=other_time, kind=FollowUp.Type.CALL)

        self.assertEqual(FollowUp.objects.filter(lead=lead).count(), 4)
        self.assertEqual(FollowUpHistory.objects.filter(followup__lead=lead).count(), 4)

    def test_history_insert_failure_rolls_back_create_and_reschedule(self):
        lead = self.make_lead(1006)
        original_time = timezone.now() + timedelta(days=3)
        history_count_before = FollowUpHistory.objects.count()

        with patch.object(FollowUpHistory, "save", side_effect=IntegrityError("synthetic history insert failure")):
            with self.assertRaises(IntegrityError):
                self.schedule(lead, at=original_time)

        self.assertFalse(FollowUp.objects.filter(lead=lead).exists())
        self.assertEqual(FollowUpHistory.objects.count(), history_count_before)

        existing = self.schedule(lead, at=original_time)
        history_count_before = FollowUpHistory.objects.count()
        changed_time = timezone.now() + timedelta(days=6)
        with patch.object(FollowUpHistory, "save", side_effect=IntegrityError("synthetic history insert failure")):
            with self.assertRaises(IntegrityError):
                update_followup(followup=existing, actor=self.admin, scheduled_at=changed_time)

        existing.refresh_from_db()
        self.assertEqual(existing.scheduled_at, original_time)
        self.assertEqual(FollowUp.objects.filter(lead=lead).count(), 1)
        self.assertEqual(FollowUpHistory.objects.filter(followup=existing).count(), history_count_before)

    def test_database_foreign_key_failure_during_history_insert_rolls_back_create(self):
        lead = self.make_lead(1007)
        followup_count_before = FollowUp.objects.filter(lead=lead).count()
        history_count_before = FollowUpHistory.objects.filter(followup__lead=lead).count()
        original_save = FollowUpHistory.save

        def save_with_invalid_actor(history, *args, **kwargs):
            # The model save below performs a real INSERT; PostgreSQL rejects its nonexistent FK.
            history.actor_id = -987654321
            return original_save(history, *args, **kwargs)

        with patch.object(FollowUpHistory, "save", new=save_with_invalid_actor):
            with self.assertRaises(IntegrityError):
                self.schedule(lead, at=timezone.now() + timedelta(days=3))

        self.assertEqual(FollowUp.objects.filter(lead=lead).count(), followup_count_before)
        self.assertEqual(FollowUpHistory.objects.filter(followup__lead=lead).count(), history_count_before)
