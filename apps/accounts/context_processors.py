from config.seo import build_canonical_url, build_static_absolute_url
from .permissions import can_manage_employees
from .counsellor_permissions import can_manage_counsellors


def navigation(request):
    return {
        "can_manage_counsellors": can_manage_counsellors(request.user),
        "can_manage_employees": can_manage_employees(request.user),
        "canonical_url": build_canonical_url(request),
        "og_image_url": build_static_absolute_url(request, "img/teachermitra-og.png"),
        "planned_modules": [
            "Follow-ups", "Calls",
            "Commissions", "Reports", "Settings",
        ],
    }
