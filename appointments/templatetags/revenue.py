from django import template
from django.db.models import Sum

from appointments.models import Receipt
from patients.access import get_active_memberships

register = template.Library()


@register.simple_tag(takes_context=True)
def opd_revenue(context):
    user = context["request"].user
    receipts = Receipt.objects.all()
    if not user.is_superuser:
        ids = [m.hospital_id for m in get_active_memberships(user) if m.role in ("HOSPITAL_ADMIN", "ACCOUNTANT")]
        if not ids:
            return "-"
        receipts = receipts.filter(appointment__patient__hospital_id__in=ids)
    total = receipts.aggregate(total=Sum("amount"))["total"] or 0
    return f"Rs. {total:,}"


@register.simple_tag(takes_context=True)
def admitted_count(context):
    from ipd.views import active
    return active(context["request"].user).count()
