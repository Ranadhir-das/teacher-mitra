from io import BytesIO
import shutil
import uuid
from pathlib import Path
from django.conf import settings
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, TransactionTestCase, override_settings
from apps.accounts.models import User
from apps.leads.models import Lead
from apps.courses.models import Course
from apps.universities.models import Country, University
from apps.applications.services import save_application


def image_upload(name="photo.png"):
    buffer = BytesIO()
    Image.new("RGB", (8, 8), "blue").save(buffer, format="PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


class WorkflowFixtureMixin:
    @staticmethod
    def create_workflow_fixtures(target):
        target.admin = User.objects.create_user("enrollment-admin@example.com", name="Admin", role="ADMIN", is_staff=True)
        target.counsellor = User.objects.create_user("enrollment-counsellor@example.com", name="Counsellor", is_staff=True)
        target.other = User.objects.create_user("enrollment-other@example.com", name="Other", is_staff=True)
        target.leader = User.objects.create_user("enrollment-leader@example.com", name="Leader", role="TEAM_LEADER", is_staff=True)
        target.partner = User.objects.create_user("enrollment-partner@example.com", name="Partner", role="PARTNER")
        target.university = University.objects.create(country=Country.objects.get_or_create(name="Test Country")[0], name="Enrollment University")
        target.course = Course.objects.create(university=target.university, name="MBA", program="MBA", duration_months=24,
            fees=1000, eligibility="Graduate", mode="ONLINE", intake="2027")
        target.lead = Lead.objects.create(full_name="Confidential student", phone="9876543210", created_by=target.admin,
            updated_by=target.admin, assigned_counsellor=target.counsellor)
        target.application = save_application(target.counsellor, {"university": target.university, "course": target.course, "status": "STARTED"}, lead_id=target.lead.pk)
        target.application = save_application(target.counsellor, {"status": "SUBMITTED"}, pk=target.application.pk)

    def setUp(self):
        super().setUp()
        test_root = (Path(settings.BASE_DIR) / ".test_documents").resolve()
        test_root.mkdir(exist_ok=True)
        directory = (test_root / uuid.uuid4().hex).resolve()
        assert directory.is_relative_to(test_root)
        directory.mkdir()
        self.addCleanup(shutil.rmtree, directory)
        setting = override_settings(PRIVATE_DOCUMENT_ROOT=directory)
        setting.enable()
        self.addCleanup(setting.disable)


@override_settings(SECURE_SSL_REDIRECT=False)
class WorkflowTestCase(WorkflowFixtureMixin, TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.create_workflow_fixtures(cls)


@override_settings(SECURE_SSL_REDIRECT=False)
class WorkflowTransactionTestCase(WorkflowFixtureMixin, TransactionTestCase):
    def setUp(self):
        self.create_workflow_fixtures(self)
        super().setUp()
