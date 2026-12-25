import re
from datetime import timedelta
from urllib.parse import quote

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from appointments.views import visible


def whatsapp_number(phone):
    digits = re.sub(r"\D", "", phone or "")
    if digits.startswith("0"):
        return "92" + digits[1:]
    if digits.startswith("3") and len(digits) == 10:
        return "92" + digits
    return digits


@login_required
def reminders(request):
    today = timezone.localdate()
    day = today if request.GET.get("d") == "today" else today + timedelta(days=1)
    items = visible(request.user).filter(date=day).exclude(status="CANCELLED").select_related("patient__hospital", "doctor").order_by("time")
    for a in items:
        text = (f"Assalam o Alaikum {a.patient.full_name}, aap ki appointment {a.doctor.name} ke saath "
                f"{a.date.strftime('%d %B %Y')} ko {a.time.strftime('%I:%M %p')} par hai. "
                f"Aap ka token number {a.token} hai. - {a.patient.hospital.name}")
        number = whatsapp_number(a.patient.phone)
        a.link = f"https://wa.me/{number}?text={quote(text)}" if len(number) >= 11 else ""
    return render(request, "reminders/list.html", {"items": items, "day": day, "is_today": day == today})
