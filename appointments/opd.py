from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404

from .models import Consultation
from .views import visible
from .roles import require_clinical
from patients.access import get_patient_queryset


class ConsultationForm(forms.ModelForm):
    class Meta:
        model = Consultation
        exclude = ["appointment"]
        widgets = {name: forms.Textarea(attrs={"rows": 3}) for name in ["symptoms", "diagnosis", "prescription"]}


@login_required
def checkup(request, pk):
    item = get_object_or_404(visible(request.user), pk=pk)
    require_clinical(request.user, item.patient.hospital_id)
    if item.status == "CANCELLED":
        messages.error(request, "Ye appointment cancel ho chuki hai.")
        return redirect("appointments:list")
    record = Consultation.objects.filter(appointment=item).first() or Consultation(appointment=item)
    form = ConsultationForm(request.POST or None, instance=record)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            form.save()
            item.status = "DONE"
            item.save()
        return redirect("appointments:slip", pk=item.pk)
    return render(request, "appointments/checkup.html", {"form": form, "a": item})


@login_required
def slip(request, pk):
    item = get_object_or_404(visible(request.user), pk=pk)
    require_clinical(request.user, item.patient.hospital_id)
    record = get_object_or_404(Consultation, appointment=item)
    return render(request, "appointments/slip.html", {"a": item, "c": record})


@login_required
def history(request, pk):
    patient = get_object_or_404(get_patient_queryset(request.user), pk=pk)
    require_clinical(request.user, patient.hospital_id)
    records = (Consultation.objects.filter(appointment__patient=patient)
               .select_related("appointment__doctor")
               .order_by("-appointment__date", "-created_at"))
    return render(request, "appointments/history.html", {"patient": patient, "records": records})
