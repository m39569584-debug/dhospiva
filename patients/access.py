from django.db.models import Q
from hospitals.models import HospitalMembership
from .models import Patient


def get_active_memberships(user):
    if not user or not user.is_authenticated or user.is_superuser:
        return []

    memberships = HospitalMembership.objects.filter(
        user=user
    ).select_related("hospital", "branch")

    return [
        membership for membership in memberships
        if getattr(
            membership,
            "is_active",
            getattr(membership, "active", True)
        )
    ]


def get_patient_queryset(user):
    if user.is_superuser:
        return Patient.objects.all()

    memberships = get_active_memberships(user)
    access_filter = Q()
    has_access = False

    for membership in memberships:
        if getattr(membership, "can_access_all_branches", False):
            access_filter |= Q(hospital_id=membership.hospital_id)
            has_access = True

        elif membership.branch_id:
            access_filter |= Q(
                hospital_id=membership.hospital_id,
                branch_id=membership.branch_id
            )
            has_access = True

    if not has_access:
        return Patient.objects.none()

    return Patient.objects.filter(access_filter).distinct()


def get_accessible_hospitals(user):
    from hospitals.models import Hospital

    if user.is_superuser:
        return Hospital.objects.all()

    hospital_ids = set()

    for membership in get_active_memberships(user):
        if (
            getattr(membership, "can_access_all_branches", False)
            or membership.branch_id
        ):
            hospital_ids.add(membership.hospital_id)

    return Hospital.objects.filter(pk__in=hospital_ids)


def get_accessible_branches(user):
    from hospitals.models import Branch

    if user.is_superuser:
        return Branch.objects.all()

    branch_filter = Q()

    for membership in get_active_memberships(user):
        if getattr(membership, "can_access_all_branches", False):
            branch_filter |= Q(hospital_id=membership.hospital_id)

        elif membership.branch_id:
            branch_filter |= Q(pk=membership.branch_id)

    return Branch.objects.filter(branch_filter).distinct()
