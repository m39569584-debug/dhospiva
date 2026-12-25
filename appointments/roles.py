from django.core.exceptions import PermissionDenied

from patients.access import get_active_memberships

CLINICAL_ROLES = ("HOSPITAL_ADMIN", "DOCTOR")


def clinical_hospitals(user):
    if user.is_superuser:
        return None
    return {m.hospital_id for m in get_active_memberships(user) if m.role in CLINICAL_ROLES}


def require_clinical(user, hospital_id):
    allowed = clinical_hospitals(user)
    if allowed is not None and hospital_id not in allowed:
        raise PermissionDenied
