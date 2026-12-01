from django.shortcuts import render
from django.views.defaults import permission_denied
from django.http import HttpResponse, JsonResponse
from django.db import connections
from django.urls import reverse
from django.views.decorators.http import require_safe
from django.views.decorators.cache import cache_control, never_cache
from xml.sax.saxutils import escape as xml_escape
import logging

from .seo import build_canonical_url


def access_denied(request, exception):
    if request.user.is_authenticated and request.user.role == "PARTNER":
        return render(request, "partner_portal/denied.html", status=403)
    return permission_denied(request, exception)


@require_safe
@never_cache
def health(request):
    return JsonResponse({"status": "ok"})


@require_safe
@never_cache
def ready(request):
    try:
        with connections["default"].cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        logging.getLogger(__name__).error("readiness_failed")
        return JsonResponse({"status": "unavailable"}, status=503)
    return JsonResponse({"status": "ok"})


@require_safe
@cache_control(public=True, max_age=3600)
def robots_txt(request):
    sitemap_url = build_canonical_url(request, reverse("sitemap-xml"))
    lines = [
        "User-agent: *",
        "Allow: /",
        "Allow: /partner/signup/",
        "Disallow: /admin/",
        "Disallow: /api/",
        "Disallow: /accounts/",
        "Disallow: /dashboard/",
        "Disallow: /leads/",
        "Disallow: /students/",
        "Disallow: /applications/",
        "Disallow: /assessments/",
        "Disallow: /documents/",
        "Disallow: /followups/",
        "Disallow: /partners/",
        "Disallow: /partner/onboarding/",
        "Disallow: /partner/leads/",
        "Disallow: /partner/reports/",
        "Disallow: /partner/profile/",
        "Disallow: /reports/",
        "Disallow: /courses/",
        "Disallow: /universities/",
        "Disallow: /countries/",
        "Disallow: /health/",
        f"Sitemap: {sitemap_url}",
        "",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")


@require_safe
@cache_control(public=True, max_age=3600)
def sitemap_xml(request):
    entries = [
        (build_canonical_url(request, reverse("landing")), "weekly", "1.0"),
        (build_canonical_url(request, reverse("partner-portal:signup")), "monthly", "0.8"),
    ]
    body = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, changefreq, priority in entries:
        body.append(
            f"  <url><loc>{xml_escape(loc)}</loc>"
            f"<changefreq>{changefreq}</changefreq>"
            f"<priority>{priority}</priority></url>"
        )
    body.append("</urlset>")
    return HttpResponse("\n".join(body) + "\n", content_type="application/xml; charset=utf-8")
