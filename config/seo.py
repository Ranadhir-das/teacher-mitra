"""SEO metadata, canonical URL, and JSON-LD structured data helpers for public pages."""
import json
from urllib.parse import urlsplit

from django.conf import settings
from django.templatetags.static import static
from django.urls import reverse
from django.utils.safestring import mark_safe

_JSON_LD_ESCAPES = {
    ord("<"): "\\u003c",
    ord(">"): "\\u003e",
    ord("&"): "\\u0026",
}

LANDING_FAQS = (
    {
        "question": "What is TeacherMitra Education CRM and who is it built for?",
        "answer": (
            "TeacherMitra is a unified education CRM and student guidance workspace built for "
            "counselling centres, education administrators, admission counsellors, and referral "
            "partners. It brings student enquiry management, counsellor call and follow-up tracking, "
            "course and university admissions, referral partner portals, and consent-protected "
            "bilingual student assessment reports into one role-scoped platform."
        ),
    },
    {
        "question": "What is included in the 34-Page Illustrated English and Bengali student report?",
        "answer": (
            "The 34-Page Illustrated Edition is available in both English and Bengali (বাংলা) and "
            "covers scientific scope and boundaries, student profile and completion status, "
            "Arch/Loop/Whorl fingerprint learning guides, multiple-intelligence radar visualizations, "
            "personality and study-style reflections, evidence-backed SWOT summaries, family and "
            "teacher guidance notes, and structured 30-, 90-, and 180-day personal development plans."
        ),
    },
    {
        "question": "How does TeacherMitra protect student biometric data and guardian consent?",
        "answer": (
            "Every fingerprint collection sheet, scan upload, pattern review, and PDF report "
            "generation or download is strictly locked behind verified student or guardian consent. "
            "Biometric impressions and private documents are stored outside public web directories "
            "and streamed only after server-side authentication, tenant, and consent checks. Revoking "
            "consent immediately disables access across both the interface and server endpoints."
        ),
    },
    {
        "question": "How does the Referral Partner Portal work and is centre data isolated?",
        "answer": (
            "Education partners can register online through the Partner Signup page and complete "
            "onboarding verification. Once approved, each partner accesses a dedicated, centre-isolated "
            "portal to submit student referrals, track live admission milestones, download consented "
            "reports, and monitor commissions without viewing any other centre's records."
        ),
    },
    {
        "question": "Can counsellors manage leads, follow-ups, and university applications in one workspace?",
        "answer": (
            "Yes. Counsellors can capture enquiries by source and priority, log calls, schedule "
            "follow-ups, maintain country, university, and course catalogues, collect student "
            "documents securely, and track every application from shortlisting through confirmed "
            "admission with timestamped activity history."
        ),
    },
    {
        "question": "What happens when a student's questionnaire or fingerprint capture is incomplete?",
        "answer": (
            "TeacherMitra never fabricates scores, diagnostics, or learning conclusions from missing "
            "inputs. Incomplete questionnaires or partial fingerprint captures are transparently labeled "
            "with honest pending indicators so counsellors, students, and families always see accurate, "
            "evidence-backed guidance."
        ),
    },
)


def build_canonical_url(request, path=None):
    """Return an absolute canonical URL without query parameters."""
    target_path = path if path is not None else request.path
    if not target_path.startswith("/"):
        target_path = f"/{target_path}"
    site_url = getattr(settings, "SITE_URL", "").strip().rstrip("/")
    if site_url:
        return f"{site_url}{target_path}"
    built = request.build_absolute_uri(target_path)
    parts = urlsplit(built)
    return f"{parts.scheme}://{parts.netloc}{parts.path}"


def build_static_absolute_url(request, static_path):
    """Return an absolute URL for a static asset."""
    return build_canonical_url(request, static(static_path))


def safe_json_ld(payload):
    """Serialize a Python structure into XSS-safe JSON for application/ld+json script tags."""
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return mark_safe(raw.translate(_JSON_LD_ESCAPES))


def build_landing_seo_context(request):
    """Build canonical, Open Graph, FAQ, and Schema.org JSON-LD context for the landing page."""
    home_url = build_canonical_url(request, reverse("landing"))
    og_image_url = build_static_absolute_url(request, "img/teachermitra-og.png")
    logo_url = build_static_absolute_url(request, "img/teachermitra-icon.png")

    org_id = f"{home_url}#organization"
    website_id = f"{home_url}#website"
    app_id = f"{home_url}#software"
    webpage_id = f"{home_url}#webpage"
    faq_id = f"{home_url}#faq"

    description = (
        "TeacherMitra unifies student enquiry CRM, counsellor follow-ups, university admissions, "
        "referral partner portals, and consent-protected 34-page English & Bengali student "
        "guidance reports in one workspace."
    )

    graph = [
        {
            "@type": "Organization",
            "@id": org_id,
            "name": "TeacherMitra",
            "alternateName": "TeacherMitra Education CRM",
            "url": home_url,
            "logo": {
                "@type": "ImageObject",
                "url": logo_url,
                "width": 256,
                "height": 256,
            },
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Kolkata",
                "addressRegion": "West Bengal",
                "addressCountry": "IN",
            },
            "contactPoint": {
                "@type": "ContactPoint",
                "contactType": "customer support",
                "availableLanguage": ["English", "Bengali"],
            },
            "description": (
                "Education CRM and holistic student guidance platform for counselling centres, "
                "admissions teams, and referral partners."
            ),
        },
        {
            "@type": "WebSite",
            "@id": website_id,
            "url": home_url,
            "name": "TeacherMitra Education CRM",
            "description": description,
            "inLanguage": ["en", "bn"],
            "publisher": {"@id": org_id},
        },
        {
            "@type": "SoftwareApplication",
            "@id": app_id,
            "name": "TeacherMitra Education CRM & Student Guidance Workspace",
            "applicationCategory": "BusinessApplication",
            "applicationSubCategory": "Education CRM and Student Counselling Software",
            "operatingSystem": "Web",
            "url": home_url,
            "image": og_image_url,
            "inLanguage": ["en", "bn"],
            "publisher": {"@id": org_id},
            "description": description,
            "featureList": [
                "Student lead capture, call logging, and counsellor follow-up scheduling",
                "Country, university, and course catalogue with end-to-end admission tracking",
                "Consent-protected fingerprint assessment studio with private biometric custody",
                "34-Page Illustrated bilingual PDF student guidance reports in English and Bengali",
                "Centre-isolated referral partner portal with live status and commission tracking",
                "Role-based access control, workload analytics, and complete audit trails",
            ],
        },
        {
            "@type": "WebPage",
            "@id": webpage_id,
            "url": home_url,
            "name": "TeacherMitra — Education CRM, Admissions & Bilingual Student Guidance",
            "description": description,
            "inLanguage": "en",
            "isPartOf": {"@id": website_id},
            "about": {"@id": app_id},
            "primaryImageOfPage": {
                "@type": "ImageObject",
                "url": og_image_url,
                "width": 1200,
                "height": 630,
            },
        },
        {
            "@type": "FAQPage",
            "@id": faq_id,
            "url": f"{home_url}#faq",
            "isPartOf": {"@id": webpage_id},
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": item["question"],
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": item["answer"],
                    },
                }
                for item in LANDING_FAQS
            ],
        },
    ]

    return {
        "canonical_url": home_url,
        "og_image_url": og_image_url,
        "seo_description": description,
        "seo_faqs": LANDING_FAQS,
        "seo_json_ld": safe_json_ld({"@context": "https://schema.org", "@graph": graph}),
    }


def build_partner_signup_seo_context(request):
    """Build canonical, BreadcrumbList, Organization, and WebPage JSON-LD for Partner Signup."""
    home_url = build_canonical_url(request, reverse("landing"))
    page_url = build_canonical_url(request, reverse("partner-portal:signup"))
    og_image_url = build_static_absolute_url(request, "img/teachermitra-og.png")
    logo_url = build_static_absolute_url(request, "img/teachermitra-icon.png")
    description = (
        "Register as a TeacherMitra referral partner to submit student referrals, track live "
        "university admission progress, download consented bilingual reports, and view transparent commissions."
    )
    graph = [
        {
            "@type": "Organization",
            "@id": f"{home_url}#organization",
            "name": "TeacherMitra",
            "url": home_url,
            "logo": {"@type": "ImageObject", "url": logo_url, "width": 256, "height": 256},
        },
        {
            "@type": "WebPage",
            "@id": f"{page_url}#webpage",
            "url": page_url,
            "name": "Become a Referral Partner — TeacherMitra Education CRM",
            "description": description,
            "inLanguage": "en",
            "isPartOf": {"@id": f"{home_url}#website"},
            "primaryImageOfPage": {"@type": "ImageObject", "url": og_image_url, "width": 1200, "height": 630},
        },
        {
            "@type": "BreadcrumbList",
            "@id": f"{page_url}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": home_url},
                {"@type": "ListItem", "position": 2, "name": "Become a Referral Partner", "item": page_url},
            ],
        },
    ]
    return {
        "canonical_url": page_url,
        "og_image_url": og_image_url,
        "seo_description": description,
        "seo_json_ld": safe_json_ld({"@context": "https://schema.org", "@graph": graph}),
    }


def build_login_seo_context(request):
    """Build canonical, WebPage, and BreadcrumbList JSON-LD for the Workspace Sign-In page."""
    home_url = build_canonical_url(request, reverse("landing"))
    page_url = build_canonical_url(request, reverse("accounts:login"))
    og_image_url = build_static_absolute_url(request, "img/teachermitra-og.png")
    description = (
        "Sign in to your TeacherMitra Education CRM workspace for student enquiries, counselling "
        "follow-ups, university admissions, referral partners, and bilingual assessment reports."
    )
    graph = [
        {
            "@type": "WebPage",
            "@id": f"{page_url}#webpage",
            "url": page_url,
            "name": "Sign in — TeacherMitra Education CRM",
            "description": description,
            "inLanguage": "en",
            "isPartOf": {"@id": f"{home_url}#website"},
        },
        {
            "@type": "BreadcrumbList",
            "@id": f"{page_url}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": home_url},
                {"@type": "ListItem", "position": 2, "name": "Sign in", "item": page_url},
            ],
        },
    ]
    return {
        "canonical_url": page_url,
        "og_image_url": og_image_url,
        "seo_description": description,
        "seo_json_ld": safe_json_ld({"@context": "https://schema.org", "@graph": graph}),
    }
