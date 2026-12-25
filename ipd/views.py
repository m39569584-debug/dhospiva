from django import forms
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from patients.access import get_patient_queryset
from .models import Admission, Bed


class AdmissionForm(forms.ModelForm):
    class Meta:
        model = Admission
        fields = ["patient", "bed"]

    def clean(self):
        data = super().clean()
        patient, bed = data.get("patient"), data.get("bed")
        if patient and bed and patient.hospital_id != bed.hospital_id:
            self.add_error("bed", "Ye bed is patient ke hospital ka nahi hai.")
        if patient and Admission.objects.filter(patient=patient, discharged_at=None).exists():
            self.add_error("patient", "Ye patient pehle se admit hai.")
        return data


def active(user):
    return Admission.objects.filter(patient__in=get_patient_queryset(user), discharged_at=None).select_related("patient", "bed")


@login_required
def admissions(request):
    patients = get_patient_queryset(request.user)
    form = AdmissionForm(request.POST or None)
    form.fields["patient"].queryset = patients
    taken = Admission.objects.filter(discharged_at=None).values("bed")
    form.fields["bed"].queryset = Bed.objects.filter(hospital__in=patients.values("hospital")).exclude(pk__in=taken)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("ipd:list")
    return render(request, "ipd/list.html", {"form": form, "items": active(request.user)})


@login_required
def discharge(request, pk):
    item = get_object_or_404(active(request.user), pk=pk)
    if request.method == "POST":
        item.discharged_at = timezone.now()
        item.save()
    return redirect("ipd:list")
