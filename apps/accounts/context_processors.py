from config.seo import build_canonical_url, build_static_absolute_url
from .permissions import can_manage_employees
from .counsellor_permissions import can_manage_counsellors


def navigation(request):
    user = getattr(request, "user", None)
    is_partner_user = bool(user and user.is_authenticated and getattr(user, "role", None) == "PARTNER")
    partner_profile_nav = None
    can_access_partner_assessments = False
    if is_partner_user:
        from apps.partners.models import Partner
        partner_profile_nav = Partner.objects.filter(user_id=user.pk).first()
        can_access_partner_assessments = bool(
            partner_profile_nav
            and partner_profile_nav.status == Partner.Status.ACTIVE
            and partner_profile_nav.fingerprint_assessment_enabled
        )

    return {
        "can_manage_counsellors": can_manage_counsellors(user) if user else False,
        "can_manage_employees": can_manage_employees(user) if user else False,
        "partner_profile_nav": partner_profile_nav,
        "can_access_partner_assessments": can_access_partner_assessments,
        "assessment_base_template": "partner_portal/base.html" if is_partner_user else "base.html",
        "canonical_url": build_canonical_url(request),
        "og_image_url": build_static_absolute_url(request, "img/teachermitra-og.png"),
        "planned_modules": [
            "Follow-ups", "Calls",
            "Commissions", "Reports", "Settings",
        ],
    }
