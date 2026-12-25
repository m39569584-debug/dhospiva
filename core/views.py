from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from appointments.models import Appointment, Receipt
from patients.access import get_patient_queryset


def home(request):
    return render(request, "core/home.html")


def make_bars(days, values):
    top = max(values) or 1
    return [{"label": d.strftime("%a"), "value": v, "pct": max(8, round(v * 100 / top)) if v else 3}
            for d, v in zip(days, values)]


@login_required
def dashboard(request):
    patients = get_patient_queryset(request.user)
    today = timezone.localdate()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]

    booked = {d: 0 for d in days}
    for d in Appointment.objects.filter(patient__in=patients, date__gte=days[0], date__lte=today).values_list("date", flat=True):
        if d in booked:
            booked[d] += 1

    money = {d: 0 for d in days}
    for r in Receipt.objects.filter(appointment__patient__in=patients, paid_at__date__gte=days[0] - timedelta(days=1)):
        d = timezone.localtime(r.paid_at).date()
        if d in money:
            money[d] += r.amount

    queue = Appointment.objects.filter(patient__in=patients, date=today, status="WAITING").select_related("patient", "doctor").order_by("time")
    waiting_count = queue.count()

    lab_pending = low_stock = 0
    try:
        from lab.models import LabOrder
        lab_pending = LabOrder.objects.filter(patient__in=patients, status="ORDERED").count()
    except Exception:
        pass
    try:
        from pharmacy.models import Medicine
        low_stock = Medicine.objects.filter(hospital__in=patients.values("hospital"), quantity__lt=10).count()
    except Exception:
        pass

    hour = timezone.localtime().hour
    greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
    return render(request, "core/dashboard.html", {
        "patient_count": patients.count(),
        "today_count": booked[today],
        "greeting": greeting,
        "user_name": request.user.first_name or request.user.username,
        "today_text": today.strftime("%A, %d %B %Y"),
        "appt_bars": make_bars(days, list(booked.values())),
        "week_total": sum(booked.values()),
        "income_bars": make_bars(days, list(money.values())),
        "income_total": sum(money.values()),
        "queue": queue[:6],
        "waiting_count": waiting_count,
        "lab_pending": lab_pending,
        "low_stock": low_stock,
        "recent": patients.order_by("-created_at")[:4],
    })
