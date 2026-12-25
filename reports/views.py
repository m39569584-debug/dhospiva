import csv
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from appointments.models import Appointment
from billing.views import hospital_ids
from lab.models import LabOrder
from patients.access import get_patient_queryset
from pharmacy.models import Dispense


def bars(rows, label, value):
    rows = [(r[label] or "-", r[value] or 0) for r in rows]
    top = max([v for _, v in rows] or [1]) or 1
    return [{"label": l, "value": v, "pct": max(4, round(v * 100 / top))} for l, v in rows]


@login_required
def reports(request):
    ids = hospital_ids(request.user)
    patients = get_patient_queryset(request.user)
    days = {"7": 7, "30": 30, "90": 90}.get(request.GET.get("d"), 30)
    today = timezone.localdate()
    start = today - timedelta(days=days - 1)

    appts = Appointment.objects.filter(patient__in=patients, date__gte=start, date__lte=today)
    if request.GET.get("export") == "appointments":
        response = HttpResponse(content_type="text/csv; charset=utf-8-sig")
        response["Content-Disposition"] = 'attachment; filename="appointments.csv"'
        response.write("\ufeff")
        out = csv.writer(response)
        out.writerow(["Date", "Time", "Token", "Patient", "Doctor", "Status"])
        for a in appts.select_related("patient", "doctor").order_by("date", "token"):
            out.writerow([a.date, a.time, a.token, a.patient.full_name, a.doctor.name, a.status])
        return response

    meds = Dispense.objects.filter(created_at__date__gte=start)
    if ids is not None:
        meds = meds.filter(medicine__hospital_id__in=ids)

    context = {
        "days": days,
        "new_patients": patients.filter(created_at__date__gte=start).count(),
        "total_patients": patients.count(),
        "appt_total": appts.count(),
        "appt_done": appts.filter(status="DONE").count(),
        "appt_cancelled": appts.filter(status="CANCELLED").count(),
        "doctors": bars(appts.values("doctor__name").annotate(n=Count("id")).order_by("-n")[:5], "doctor__name", "n"),
        "tests": bars(LabOrder.objects.filter(patient__in=patients, created_at__date__gte=start)
                      .values("test__name").annotate(n=Count("id")).order_by("-n")[:5], "test__name", "n"),
        "medicines": bars(meds.values("medicine__name").annotate(q=Sum("quantity")).order_by("-q")[:5], "medicine__name", "q"),
        "gender": bars(patients.values("gender").annotate(n=Count("id")).order_by("-n"), "gender", "n"),
    }
    return render(request, "reports/reports.html", context)
