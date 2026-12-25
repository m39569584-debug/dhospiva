from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from patients.access import get_patient_queryset
from .models import Appointment
from .roles import clinical_hospitals
from doctors.models import Doctor

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["patient", "doctor", "date", "time"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"}), "time": forms.TimeInput(attrs={"type": "time"})}

    def clean(self):
        data = super().clean()
        patient, doctor = data.get("patient"), data.get("doctor")
        if patient and doctor and doctor.department.hospital_id != patient.hospital_id:
            self.add_error("doctor", "Ye doctor is patient ke hospital ka nahi hai.")
        return data

def visible(user):
    return Appointment.objects.filter(patient__in=get_patient_queryset(user)).select_related("patient", "doctor")

@login_required
def appointment_list(request):
    form = AppointmentForm(request.POST or None, initial={"date": timezone.localdate()})
    patients = get_patient_queryset(request.user)
    form.fields["patient"].queryset = patients
    form.fields["doctor"].queryset = Doctor.objects.filter(department__hospital__in=patients.values("hospital"))
    if request.method == "POST" and form.is_valid():
        item = form.save()
        messages.success(request, f"Appointment saved. Token {item.token}")
        return redirect("appointments:list")
    items = visible(request.user).filter(date__gte=timezone.localdate())
    allowed = clinical_hospitals(request.user)
    for a in items:
        a.clinical = allowed is None or a.patient.hospital_id in allowed
    return render(request, "appointments/list.html", {"form": form, "items": items})

@login_required
def set_status(request, pk, status):
    item = get_object_or_404(visible(request.user), pk=pk)
    if request.method == "POST" and status in ("DONE", "CANCELLED"):
        item.status = status
        item.save()
    return redirect("appointments:list")
