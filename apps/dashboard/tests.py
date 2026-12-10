from datetime import timedelta

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.leads.models import Lead
from apps.leads.services import create_lead


@override_settings(SECURE_SSL_REDIRECT=False)
class DashboardFilterTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user("dashboard-filter@example.invalid", name="Dashboard Admin", role="ADMIN")
        cls.recent = create_lead(cls.admin, {"full_name": "Recent Filter Lead", "phone": "12025550801"})
        cls.older = create_lead(cls.admin, {"full_name": "Older Filter Lead", "phone": "12025550802"})
        Lead.objects.filter(pk=cls.older.pk).update(created_at=timezone.now() - timedelta(days=40))

    def test_date_filters_change_lead_and_chart_data(self):
        self.client.force_login(self.admin)
        recent = self.client.get(reverse("dashboard:index"), {"period": "7d"})
        self.assertEqual(recent.context["cards"][0]["value"], 1)
        self.assertEqual(recent.context["status_chart_data"], [{"label": "New", "value": 1}])
        self.assertNotContains(recent, "Older Filter Lead")

        all_time = self.client.get(reverse("dashboard:index"), {"period": "all"})
        self.assertEqual(all_time.context["cards"][0]["value"], 2)
        self.assertEqual(len(all_time.context["trend_chart_data"]["labels"]), 6)

        invalid = self.client.get(reverse("dashboard:index"), {"period": "unknown"})
        self.assertEqual(invalid.context["period"], "month")
        self.assertEqual(invalid.context["cards"][0]["value"], 1)

    def test_redesigned_dashboard_renders_compact_kpis_and_local_charts(self):
        self.client.force_login(self.admin)
        resp = self.client.get(reverse("dashboard:index"), {"period": "all"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "vendor/chart.umd.min.js")
        self.assertContains(resp, "js/dashboard.js")
        self.assertNotContains(resp, "cdn.jsdelivr.net")
        for canvas_id in ("monthlyTrend", "statusDoughnut", "funnelBar", "sourcesBar", "mixDoughnut"):
            self.assertContains(resp, f'id="{canvas_id}"')
        self.assertIn("priority_chart_data", resp.context)
        self.assertIn("partner_chart_data", resp.context)
        self.assertIn("quick_stage_pills", resp.context)
        self.assertGreaterEqual(len(resp.context["quick_stage_pills"]), 5)


@override_settings(SECURE_SSL_REDIRECT=False)
class LandingAndSeoTests(TestCase):
    def test_landing_page_seo_metadata_and_json_ld(self):
        import json
        import re
        from config.seo import LANDING_FAQS

        resp = self.client.get(reverse("landing") + "?utm_source=test&utm_medium=social")
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode("utf-8")

        # Canonical URL strips query strings
        self.assertIn('<link rel="canonical" href="http://testserver/">', html)
        self.assertIn('name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"', html)
        self.assertIn('property="og:image" content="http://testserver/static/img/teachermitra-og.png"', html)
        self.assertIn('property="og:image:width" content="1200"', html)
        self.assertIn('property="og:image:height" content="630"', html)
        self.assertIn('name="twitter:card" content="summary_large_image"', html)
        self.assertIn('rel="manifest"', html)

        # Single H1 and exact FAQ parity with JSON-LD FAQPage
        self.assertEqual(len(re.findall(r"<h1\b", html)), 1)
        match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        self.assertEqual(data["@context"], "https://schema.org")
        types = {node["@type"] for node in data["@graph"]}
        self.assertEqual(types, {"Organization", "WebSite", "SoftwareApplication", "WebPage", "FAQPage"})

        faq_node = next(node for node in data["@graph"] if node["@type"] == "FAQPage")
        self.assertEqual(len(faq_node["mainEntity"]), len(LANDING_FAQS))
        for expected, schema_q in zip(LANDING_FAQS, faq_node["mainEntity"]):
            self.assertEqual(schema_q["name"], expected["question"])
            self.assertEqual(schema_q["acceptedAnswer"]["text"], expected["answer"])
            self.assertIn(expected["question"], html)

    @override_settings(SITE_URL="https://teachermitra.com")
    def test_robots_txt_and_sitemap_xml_respect_site_url(self):
        import xml.etree.ElementTree as ET

        robots = self.client.get(reverse("robots-txt"))
        self.assertEqual(robots.status_code, 200)
        self.assertEqual(robots["Content-Type"], "text/plain; charset=utf-8")
        robots_text = robots.content.decode("utf-8")
        self.assertIn("Allow: /", robots_text)
        self.assertIn("Allow: /partner/signup/", robots_text)
        self.assertIn("Allow: /static/", robots_text)
        self.assertIn("Disallow: /admin/", robots_text)
        self.assertIn("Disallow: /workspace/", robots_text)
        self.assertIn("Disallow: /assessments/", robots_text)
        self.assertIn("Disallow: /media/", robots_text)
        self.assertIn("Disallow: /private_documents/", robots_text)
        self.assertIn("Sitemap: https://teachermitra.com/sitemap.xml", robots_text)

        sitemap = self.client.get(reverse("sitemap-xml"))
        self.assertEqual(sitemap.status_code, 200)
        self.assertEqual(sitemap["Content-Type"], "application/xml; charset=utf-8")
        root = ET.fromstring(sitemap.content)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [el.text for el in root.findall("sm:url/sm:loc", ns)]
        lastmods = [el.text for el in root.findall("sm:url/sm:lastmod", ns)]
        self.assertEqual(
            locs,
            [
                "https://teachermitra.com/",
                "https://teachermitra.com/partner/signup/",
            ],
        )
        self.assertEqual(len(lastmods), 2)
        for lm in lastmods:
            self.assertRegex(lm, r"^\d{4}-\d{2}-\d{2}$")

    def test_robots_directives_for_login_signup_and_private_dashboard(self):
        import json
        import re

        login_resp = self.client.get(reverse("accounts:login"))
        self.assertEqual(login_resp.status_code, 200)
        self.assertContains(login_resp, '<meta name="robots" content="noindex, follow">')
        self.assertContains(login_resp, '<link rel="canonical" href="http://testserver/accounts/login/">')
        self.assertContains(login_resp, 'property="og:title" content="Sign in — TeacherMitra Education CRM"')
        self.assertContains(login_resp, 'name="twitter:card" content="summary_large_image"')
        self.assertContains(login_resp, 'type="image/webp"')
        login_html = login_resp.content.decode("utf-8")
        login_ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', login_html, re.S)
        self.assertIsNotNone(login_ld)
        self.assertEqual({n["@type"] for n in json.loads(login_ld.group(1))["@graph"]}, {"WebPage", "BreadcrumbList"})

        signup_resp = self.client.get(reverse("partner-portal:signup"))
        self.assertEqual(signup_resp.status_code, 200)
        self.assertContains(signup_resp, '<meta name="robots" content="index, follow">')
        self.assertContains(signup_resp, '<link rel="canonical" href="http://testserver/partner/signup/">')
        self.assertContains(signup_resp, 'property="og:title" content="Become a Referral Partner — TeacherMitra Education CRM"')
        self.assertContains(signup_resp, 'name="twitter:title" content="Become a Referral Partner — TeacherMitra Education CRM"')
        self.assertContains(signup_resp, 'type="image/webp"')
        self.assertContains(signup_resp, f'href="{reverse("landing")}"')
        signup_html = signup_resp.content.decode("utf-8")
        self.assertEqual(len(re.findall(r"<h1\b", signup_html)), 1)
        signup_ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', signup_html, re.S)
        self.assertIsNotNone(signup_ld)
        self.assertEqual(
            {n["@type"] for n in json.loads(signup_ld.group(1))["@graph"]},
            {"Organization", "WebPage", "BreadcrumbList"},
        )

        # Verify landing internal #anchor links resolve to real IDs and WebP images are used
        landing_html = self.client.get(reverse("landing")).content.decode("utf-8")
        self.assertIn('type="image/webp"', landing_html)
        anchor_targets = set(re.findall(r'href="#([a-zA-Z0-9_-]+)"', landing_html))
        dom_ids = set(re.findall(r'\bid="([a-zA-Z0-9_-]+)"', landing_html))
        self.assertTrue(anchor_targets.issubset(dom_ids), f"Broken #anchors: {anchor_targets - dom_ids}")

        admin = User.objects.create_user("seo-admin@example.invalid", name="SEO Admin", role="ADMIN")
        self.client.force_login(admin)
        dash_resp = self.client.get(reverse("dashboard:index"))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, '<meta name="robots" content="noindex, nofollow">')
