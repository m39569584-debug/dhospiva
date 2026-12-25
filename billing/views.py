from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Sum
from django.shortcuts import render
from django.utils import timezone

from appointments.models import Receipt
from lab.models import LabOrder
from patients.access import get_active_memberships
from pharmacy.models import Dispense


def hospital_ids(user):
    if user.is_superuser:
        return None
    ids = [m.hospital_id for m in get_active_memberships(user) if m.role in ("HOSPITAL_ADMIN", "ACCOUNTANT")]
    if not ids:
        raise PermissionDenied
    return ids


@login_required
def billing(request):
    ids = hospital_ids(request.user)
    period = request.GET.get("p", "today")
    today = timezone.localdate()
    start = {"today": today, "week": today - timedelta(days=6), "month": today.replace(day=1)}.get(period, today)
    if period not in ("today", "week", "month"):
        period = "today"

    receipts = Receipt.objects.filter(paid_at__date__gte=start).select_related("appointment__patient")
    sales = Dispense.objects.filter(created_at__date__gte=start).select_related("medicine")
    labs = LabOrder.objects.filter(status="DONE", completed_at__date__gte=start).select_related("patient", "test")
    if ids is not None:
        receipts = receipts.filter(appointment__patient__hospital_id__in=ids)
        sales = sales.filter(medicine__hospital_id__in=ids)
        labs = labs.filter(patient__hospital_id__in=ids)

    opd = receipts.aggregate(t=Sum("amount"))["t"] or 0
    pharmacy = sales.aggregate(t=Sum("total"))["t"] or 0
    lab = labs.aggregate(t=Sum("test__price"))["t"] or 0

    rows = [{"when": r.paid_at, "kind": "OPD fee", "who": r.appointment.patient.full_name, "amount": r.amount} for r in receipts]
    rows += [{"when": s.created_at, "kind": "Pharmacy", "who": f"{s.medicine.name} x {s.quantity}", "amount": s.total} for s in sales]
    rows += [{"when": l.completed_at, "kind": "Laboratory", "who": f"{l.patient.full_name} ({l.test.name})", "amount": l.test.price} for l in labs]
    rows.sort(key=lambda r: r["when"], reverse=True)
    return render(request, "billing/summary.html", {
        "period": period, "opd": opd, "pharmacy": pharmacy, "lab": lab,
        "total": opd + pharmacy + lab, "rows": rows[:30]})
