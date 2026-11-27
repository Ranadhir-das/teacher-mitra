from django.core.exceptions import PermissionDenied
from django.db.models import Q
from apps.accounts.models import User
from apps.assessments.models import Assessment, AssessmentCentre


def can_manage_assessments(user):
    """Internal admins and team leaders have broad assessment management rights."""
    return bool(user.is_authenticated and user.is_active and user.role in (
        User.Role.SUPER_ADMIN,
        User.Role.ADMIN,
        User.Role.TEAM_LEADER,
    ))


def can_review_assessments(user):
    """Internal counsellors, team leaders, and admins can review and classify fingerprints."""
    return bool(user.is_authenticated and user.is_active and user.role in (
        User.Role.SUPER_ADMIN,
        User.Role.ADMIN,
        User.Role.TEAM_LEADER,
        User.Role.COUNSELLOR,
    ))


def can_record_consent(user, assessment=None):
    """
    Authorized staff and partner agents can review and record biometric consent:
    - Internal Super Admins, Admins, and Team Leaders
    - Internal Counsellors (for internal centres or assigned assessments)
    - Partner Agents (for assessments belonging to their partner centres)
    """
    if not user.is_authenticated or not user.is_active:
        return False

    if user.role in (User.Role.SUPER_ADMIN, User.Role.ADMIN, User.Role.TEAM_LEADER):
        return True

    if user.role in (User.Role.COUNSELLOR, User.Role.PARTNER):
        if assessment is not None:
            return visible_assessments(user).filter(pk=assessment.pk).exists()
        return True

    return False


def get_user_centres(user):
    """
    Returns AssessmentCentre queryset accessible to the user.
    - Super admins & internal admins: all active centres.
    - Partners: strictly centres linked to their partner organization.
    - Counsellors: internal centres.
    """
    if not user.is_authenticated or not user.is_active:
        return AssessmentCentre.objects.none()

    if user.role in (User.Role.SUPER_ADMIN, User.Role.ADMIN, User.Role.TEAM_LEADER):
        return AssessmentCentre.objects.all()

    if user.role == User.Role.PARTNER:
        partner = getattr(user, "partner_profile", None)
        if not partner:
            return AssessmentCentre.objects.none()
        return AssessmentCentre.objects.filter(partner=partner)

    # Counsellors have access to internal centres (partner is null)
    return AssessmentCentre.objects.filter(partner__isnull=True)


def visible_assessments(user):
    """
    Enforces strict tenant / centre boundary:
    - Super Admin / Admin: all assessments
    - Counsellor: internal centre assessments or assigned directly
    - Partner: strictly assessments belonging to their partner's centres
    """
    if not user.is_authenticated or not user.is_active:
        return Assessment.objects.none()

    if user.role in (User.Role.SUPER_ADMIN, User.Role.ADMIN, User.Role.TEAM_LEADER):
        return Assessment.objects.all()

    if user.role == User.Role.PARTNER:
        partner = getattr(user, "partner_profile", None)
        if not partner:
            return Assessment.objects.none()
        return Assessment.objects.filter(centre__partner=partner)

    if user.role == User.Role.COUNSELLOR:
        return Assessment.objects.filter(
            Q(centre__partner__isnull=True) | Q(assigned_counsellor=user)
        )

    return Assessment.objects.none()


def require_assessment_access(user, assessment):
    """Validates that user has permission to access this specific assessment."""
    if not visible_assessments(user).filter(pk=assessment.pk).exists():
        raise PermissionDenied("You are not authorized to access this assessment record.")
