import io

import openpyxl
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.accounts.models import Team, User
from apps.leads.imports import (
    build_sample_csv,
    build_sample_xlsx,
    import_leads_from_file,
    parse_lead_spreadsheet,
)
from apps.leads.models import Lead, LeadStatusHistory
from apps.partners.models import Partner


def make_csv(text, name="leads.csv"):
    return SimpleUploadedFile(name, text.encode("utf-8"), content_type="text/csv")


def make_xlsx(rows, name="leads.xlsx"):
    wb = openpyxl.Workbook()
    ws = wb.active
    for row in rows:
        ws.append(list(row))
    out = io.BytesIO()
    wb.save(out)
    wb.close()
    return SimpleUploadedFile(
        name,
        out.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@override_settings(SECURE_SSL_REDIRECT=False)
class LeadBulkImportTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            "import-admin@example.com", name="Admin User", role=User.Role.ADMIN
        )
        self.tl = User.objects.create_user(
            "import-tl@example.com", name="Team Lead", role=User.Role.TEAM_LEADER
        )
        self.counsellor = User.objects.create_user(
            "import-counsellor@example.com", name="Counsellor", role=User.Role.COUNSELLOR
        )
        self.team = Team.objects.create(name="North Team", leader=self.tl)
        self.team.members.add(self.counsellor)

        self.partner_user = User.objects.create_user(
            "import-partner@example.com", name="Active Partner User", role=User.Role.PARTNER
        )
        self.partner = Partner.objects.create(
            business_name="Sunrise Edu Partners",
            contact_person="Rohan Roy",
            email="import-partner@example.com",
            phone="9876500001",
            user=self.partner_user,
            status=Partner.Status.ACTIVE,
            created_by=self.admin,
        )

        self.pending_partner_user = User.objects.create_user(
            "pending-partner@example.com", name="Pending Partner", role=User.Role.PARTNER
        )
        self.pending_partner = Partner.objects.create(
            business_name="Pending Org",
            contact_person="Neha",
            email="pending-partner@example.com",
            phone="9876500002",
            user=self.pending_partner_user,
            status=Partner.Status.SUBMITTED,
            created_by=self.admin,
        )

    def test_admin_csv_import_flexible_headers_duplicates_and_invalid_rows(self):
        Lead.objects.create(
            full_name="Existing CRM Student",
            phone="9876543210",
            lead_source=Lead.Source.WEBSITE,
            created_by=self.admin,
            updated_by=self.admin,
        )

        csv_body = (
            "\ufeffStudent Name,Mobile Number,City\n"
            "Aarav Sen,+91 98300-11223,Kolkata\n"
            "Priya Das,9830011224.0,Howrah\n"
            "Duplicate CRM,9876543210,Delhi\n"
            "Duplicate In File,9830011223,Kolkata\n"
            ",9830011225,Blank Name\n"
            "Bad Phone,123,Too Short\n"
            "   ,   ,   \n"
        )
        self.client.force_login(self.admin)
        resp = self.client.post(
            reverse("leads:import"),
            {
                "file": make_csv(csv_body),
                "lead_source": Lead.Source.FACEBOOK,
                "skip_duplicates": "on",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Imported 2 leads")

        aarav = Lead.objects.get(phone="919830011223")
        priya = Lead.objects.get(phone="9830011224")
        self.assertEqual(aarav.full_name, "Aarav Sen")
        self.assertEqual(aarav.lead_source, Lead.Source.FACEBOOK)
        self.assertEqual(aarav.status, Lead.Status.NEW)
        self.assertIsNone(aarav.partner)
        # Only Name & Phone are imported for now; extra columns are ignored
        self.assertEqual(aarav.city, "")
        self.assertEqual(priya.full_name, "Priya Das")
        self.assertEqual(priya.phone, "9830011224")
        self.assertTrue(LeadStatusHistory.objects.filter(lead=aarav, new_status=Lead.Status.NEW).exists())

        # Total leads: 1 pre-existing + 2 newly imported = 3
        self.assertEqual(Lead.objects.count(), 3)

    def test_admin_xlsx_import_handles_numeric_and_float_phone_cells(self):
        xlsx = make_xlsx([
            ["Full Name", "Number", "Extra Ignored"],
            ["Subham Ghosh", 9876543211, "ignored"],
            ["Ananya Roy", 9876543212.0, "ignored"],
            ["", "", ""],
            ["Ritu Verma", "+91 98765 43213", "ignored"],
        ])
        self.client.force_login(self.admin)
        resp = self.client.post(
            reverse("leads:import"),
            {
                "file": xlsx,
                "lead_source": Lead.Source.WHATSAPP,
                "skip_duplicates": "on",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Imported 3 leads")
        self.assertTrue(Lead.objects.filter(full_name="Subham Ghosh", phone="9876543211").exists())
        self.assertTrue(Lead.objects.filter(full_name="Ananya Roy", phone="9876543212").exists())
        self.assertTrue(Lead.objects.filter(full_name="Ritu Verma", phone="919876543213").exists())

    def test_admin_can_explicitly_allow_duplicates_when_unchecked(self):
        Lead.objects.create(
            full_name="Original",
            phone="9876543299",
            created_by=self.admin,
            updated_by=self.admin,
        )
        result = import_leads_from_file(
            self.admin,
            make_csv("Name,Phone\nSecond Copy,9876543299\n"),
            lead_source=Lead.Source.CALL,
            skip_duplicates=False,
        )
        self.assertEqual(result["imported_count"], 1)
        self.assertEqual(Lead.objects.filter(phone="9876543299").count(), 2)

    def test_partner_xlsx_and_csv_import_attribution_and_duplicate_privacy(self):
        # Secret internal CRM lead — partner must NEVER see its name or details
        Lead.objects.create(
            full_name="Confidential Internal Student",
            phone="9876511111",
            lead_source=Lead.Source.WEBSITE,
            created_by=self.admin,
            updated_by=self.admin,
        )

        xlsx = make_xlsx([
            ["Name", "Phone"],
            ["Partner Lead One", 9876522221],
            ["Partner Lead Two", "9876522222"],
            ["Conflicting Student", 9876511111],
        ], name="partner_batch.xlsx")

        self.client.force_login(self.partner_user)
        resp = self.client.post(
            reverse("partner-portal:import"),
            {"file": xlsx, "skip_duplicates": "on"},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Imported 2 student referrals")
        self.assertContains(resp, "Phone number already exists in TeacherMitra.")
        self.assertNotContains(resp, "Confidential Internal Student")

        imported = list(Lead.objects.filter(partner=self.partner).order_by("phone"))
        self.assertEqual(len(imported), 2)
        self.assertEqual(imported[0].full_name, "Partner Lead One")
        self.assertEqual(imported[0].phone, "9876522221")
        self.assertEqual(imported[0].lead_source, Lead.Source.PARTNER)
        self.assertEqual(imported[0].created_by_id, self.partner_user.pk)

        # Partner cannot inject unauthorized fields (e.g., lead_source)
        tamper = self.client.post(
            reverse("partner-portal:import"),
            {
                "file": make_csv("Name,Phone\nTamper Test,9876522229\n"),
                "skip_duplicates": "on",
                "lead_source": "WEBSITE",
            },
        )
        self.assertEqual(tamper.status_code, 200)
        self.assertContains(tamper, "Only the displayed import fields are permitted.")
        self.assertFalse(Lead.objects.filter(phone="9876522229").exists())

    def test_role_and_approval_permissions_enforced(self):
        # Unauthenticated redirects to login
        self.assertEqual(self.client.get(reverse("leads:import")).status_code, 302)
        self.assertEqual(self.client.get(reverse("partner-portal:import")).status_code, 302)

        # Counsellor & Team Leader are denied admin import AND partner import
        for staff_user in (self.counsellor, self.tl):
            self.client.force_login(staff_user)
            self.assertEqual(self.client.get(reverse("leads:import")).status_code, 403)
            self.assertEqual(self.client.get(reverse("leads:import-sample")).status_code, 403)
            self.assertEqual(self.client.get(reverse("partner-portal:import")).status_code, 403)
            with self.assertRaises(PermissionDenied):
                import_leads_from_file(staff_user, make_csv("Name,Phone\nTest,9876543210\n"))

        # Active partner cannot access admin import routes
        self.client.force_login(self.partner_user)
        self.assertEqual(self.client.get(reverse("leads:import")).status_code, 403)
        self.assertEqual(self.client.get(reverse("leads:import-sample")).status_code, 403)
        self.assertEqual(self.client.get(reverse("partner-portal:import")).status_code, 200)

        # Unapproved (SUBMITTED) partner cannot access partner import routes
        self.client.force_login(self.pending_partner_user)
        self.assertEqual(self.client.get(reverse("partner-portal:import")).status_code, 403)
        self.assertEqual(self.client.get(reverse("partner-portal:import-sample")).status_code, 403)
        with self.assertRaises(PermissionDenied):
            import_leads_from_file(
                self.pending_partner_user,
                make_csv("Name,Phone\nBlocked,9876543210\n"),
                partner=self.pending_partner,
            )

    def test_validation_errors_for_bad_files_and_missing_headers(self):
        with self.assertRaises(ValidationError):
            parse_lead_spreadsheet(SimpleUploadedFile("old.xls", b"legacy", content_type="application/vnd.ms-excel"))
        with self.assertRaises(ValidationError):
            parse_lead_spreadsheet(SimpleUploadedFile("notes.txt", b"Name,Phone\nA,9876543210", content_type="text/plain"))
        with self.assertRaises(ValidationError):
            parse_lead_spreadsheet(SimpleUploadedFile("corrupt.xlsx", b"not-a-zip", content_type="application/octet-stream"))
        with self.assertRaises(ValidationError):
            parse_lead_spreadsheet(make_csv("Email,City\na@b.com,Kolkata\n"))
        with self.assertRaises(ValidationError):
            parse_lead_spreadsheet(make_csv("Name,Phone\n"))

    def test_sample_templates_download_and_round_trip(self):
        self.client.force_login(self.admin)
        xlsx_resp = self.client.get(reverse("leads:import-sample") + "?format=xlsx")
        self.assertEqual(xlsx_resp.status_code, 200)
        self.assertIn("teachermitra_leads_sample.xlsx", xlsx_resp["Content-Disposition"])

        csv_resp = self.client.get(reverse("leads:import-sample") + "?format=csv")
        self.assertEqual(csv_resp.status_code, 200)
        self.assertIn("teachermitra_leads_sample.csv", csv_resp["Content-Disposition"])

        self.client.force_login(self.partner_user)
        p_xlsx = self.client.get(reverse("partner-portal:import-sample") + "?format=xlsx")
        self.assertEqual(p_xlsx.status_code, 200)
        p_csv = self.client.get(reverse("partner-portal:import-sample") + "?format=csv")
        self.assertEqual(p_csv.status_code, 200)

        # Verify generated samples parse cleanly through our own parser
        _, csv_rows = parse_lead_spreadsheet(
            SimpleUploadedFile("sample.csv", build_sample_csv(), content_type="text/csv")
        )
        _, xlsx_rows = parse_lead_spreadsheet(
            SimpleUploadedFile(
                "sample.xlsx",
                build_sample_xlsx(),
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        )
        self.assertEqual(len(csv_rows), 2)
        self.assertEqual(len(xlsx_rows), 2)

    def test_import_entry_buttons_visible_on_admin_and_partner_screens(self):
        self.client.force_login(self.admin)
        admin_leads = self.client.get(reverse("leads:list"))
        self.assertContains(admin_leads, reverse("leads:import"))

        # Counsellor does NOT see admin import button on leads list
        self.client.force_login(self.counsellor)
        counsellor_leads = self.client.get(reverse("leads:list"))
        self.assertNotContains(counsellor_leads, reverse("leads:import"))

        # Active partner sees import button on dashboard & leads list
        self.client.force_login(self.partner_user)
        self.assertContains(self.client.get(reverse("partner-portal:dashboard")), reverse("partner-portal:import"))
        self.assertContains(self.client.get(reverse("partner-portal:leads")), reverse("partner-portal:import"))
