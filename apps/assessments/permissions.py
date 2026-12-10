from django.core.exceptions import PermissionDenied
from django.db.models import Q
from apps.accounts.models import User
from apps.assessments.models import Assessment, AssessmentCentre


def _get_active_authorized_partner(user):
    """
    Return the Partner record only when the user is a PARTNER whose account is
    APPROVED (ACTIVE) and explicitly enabled for Fingerprint Assessments by an admin.
    Queries the database directly so permission changes take effect immediately.
    """
    if not user or not user.is_authenticated or not user.is_active or user.role != User.Role.PARTNER:
        return None
    from apps.partners.models import Partner
    return Partner.objects.filter(
        user_id=user.pk,
        status=Partner.Status.ACTIVE,
        fingerprint_assessment_enabled=True,
    ).first()


def can_use_fingerprint_assessments(user):
    """
    Strict module-level gate for Fingerprint Assessments:
    - Internal staff (Super Admin, Admin, Team Leader, Counsellor): allowed.
    - Partner users: ONLY allowed when approved (ACTIVE) AND admin-enabled
      (`Partner.fingerprint_assessment_enabled=True`).
    """
    if not user or not user.is_authenticated or not user.is_active:
        return False

    if user.role in (
        User.Role.SUPER_ADMIN,
        User.Role.ADMIN,
        User.Role.TEAM_LEADER,
        User.Role.COUNSELLOR,
    ):
        return True

    if user.role == User.Role.PARTNER:
        return _get_active_authorized_partner(user) is not None

    return False


def require_fingerprint_assessment_access(user):
    """Raise PermissionDenied unless the user is authorized for Fingerprint Assessments."""
    if not can_use_fingerprint_assessments(user):
        raise PermissionDenied(
            "Fingerprint Assessment access is restricted to admin-authorized partners. "
            "Contact your TeacherMitra administrator to enable this module for your account."
        )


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
    Authorized staff and authorized partner agents can review and record biometric consent:
    - Internal Super Admins, Admins, and Team Leaders
    - Internal Counsellors (for internal centres or assigned assessments)
    - Admin-authorized Partner Agents (for assessments belonging to their partner centres)
    """
    if not user.is_authenticated or not user.is_active:
        return False

    if user.role in (User.Role.SUPER_ADMIN, User.Role.ADMIN, User.Role.TEAM_LEADER):
        return True

    if user.role == User.Role.PARTNER:
        if not can_use_fingerprint_assessments(user):
            return False
        if assessment is not None:
            return visible_assessments(user).filter(pk=assessment.pk).exists()
        return True

    if user.role == User.Role.COUNSELLOR:
        if assessment is not None:
            return visible_assessments(user).filter(pk=assessment.pk).exists()
        return True

    return False


def get_user_centres(user):
    """
    Returns AssessmentCentre queryset accessible to the user.
    - Super admins & internal admins: all centres.
    - Partners: strictly active centres linked to their partner organization,
      ONLY when the partner is approved (ACTIVE) and fingerprint_assessment_enabled=True.
    - Counsellors: internal centres.
    """
    if not user.is_authenticated or not user.is_active:
        return AssessmentCentre.objects.none()

    if user.role in (User.Role.SUPER_ADMIN, User.Role.ADMIN, User.Role.TEAM_LEADER):
        return AssessmentCentre.objects.all()

    if user.role == User.Role.PARTNER:
        partner = _get_active_authorized_partner(user)
        if not partner:
            return AssessmentCentre.objects.none()
        return AssessmentCentre.objects.filter(partner=partner, is_active=True)

    # Counsellors have access to internal centres (partner is null)
    return AssessmentCentre.objects.filter(partner__isnull=True)


def visible_assessments(user):
    """
    Enforces strict tenant / centre boundary:
    - Super Admin / Admin / Team Leader: all assessments
    - Counsellor: internal centre assessments or assigned directly
    - Partner: strictly assessments belonging to their partner's centres,
      ONLY when approved (ACTIVE) and explicitly authorized for Fingerprint Assessments
    """
    if not user.is_authenticated or not user.is_active:
        return Assessment.objects.none()

    if user.role in (User.Role.SUPER_ADMIN, User.Role.ADMIN, User.Role.TEAM_LEADER):
        return Assessment.objects.all()

    if user.role == User.Role.PARTNER:
        partner = _get_active_authorized_partner(user)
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
    require_fingerprint_assessment_access(user)
    if not visible_assessments(user).filter(pk=assessment.pk).exists():
        raise PermissionDenied("You are not authorized to access this assessment record.")
