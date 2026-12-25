from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from appointments.roles import clinical_hospitals
from patients.access import get_patient_queryset, get_accessible_hospitals, get_active_memberships
from .models import LabTest, LabOrder

LAB_ROLES = ("HOSPITAL_ADMIN", "LAB_TECHNICIAN")


def lab_hospitals(user):
    if user.is_superuser:
        return None
    return {m.hospital_id for m in get_active_memberships(user) if m.role in LAB_ROLES}


def can_view(user, hospital_id):
    if user.is_superuser:
        return True
    return hospital_id in (lab_hospitals(user) | clinical_hospitals(user))


class OrderForm(forms.ModelForm):
    class Meta:
        model = LabOrder
        fields = ["patient", "test"]

    def clean(self):
        data = super().clean()
        patient, test = data.get("patient"), data.get("test")
        if patient and test and patient.hospital_id != test.hospital_id:
            self.add_error("test", "Ye test is patient ke hospital ka nahi hai.")
        return data


class LabTestForm(forms.ModelForm):
    class Meta:
        model = LabTest
        fields = ["hospital", "name", "price", "normal_range"]


class ResultForm(forms.Form):
    result = forms.CharField(widget=forms.Textarea(attrs={"rows": 6}))


@login_required
def lab_list(request):
    patients = get_patient_queryset(request.user)
    allowed = lab_hospitals(request.user)
    hospitals = get_accessible_hospitals(request.user)
    if allowed is not None:
        hospitals = hospitals.filter(pk__in=allowed)
    kind = request.POST.get("kind")
    order = OrderForm(request.POST if kind == "order" else None, prefix="o")
    test = LabTestForm(request.POST if kind == "test" else None, prefix="t")
    order.fields["patient"].queryset = patients
    order.fields["test"].queryset = LabTest.objects.filter(hospital__in=patients.values("hospital"))
    test.fields["hospital"].queryset = hospitals
    for form in (order, test):
        if form.is_bound and form.is_valid():
            item = form.save(commit=False)
            if form is order:
                item.ordered_by = request.user
            item.save()
            messages.success(request, "Saved.")
            return redirect("lab:list")
    orders = list(LabOrder.objects.filter(patient__in=patients).select_related("patient", "test"))
    for o in orders:
        o.can_enter = allowed is None or o.patient.hospital_id in allowed
        o.can_see = can_view(request.user, o.patient.hospital_id)
    return render(request, "lab/list.html", {"order": order, "test": test, "orders": orders, "can_add": hospitals.exists()})


def get_order(user, pk):
    return get_object_or_404(LabOrder.objects.filter(patient__in=get_patient_queryset(user)).select_related("patient", "test"), pk=pk)


@login_required
def enter_result(request, pk):
    item = get_order(request.user, pk)
    allowed = lab_hospitals(request.user)
    if allowed is not None and item.patient.hospital_id not in allowed:
        raise PermissionDenied
    form = ResultForm(request.POST or None, initial={"result": item.result})
    if request.method == "POST" and form.is_valid():
        item.result = form.cleaned_data["result"]
        item.status = "DONE"
        item.completed_at = timezone.now()
        item.save()
        return redirect("lab:report", pk=item.pk)
    return render(request, "lab/result.html", {"form": form, "o": item})


@login_required
def report(request, pk):
    item = get_order(request.user, pk)
    if not can_view(request.user, item.patient.hospital_id):
        raise PermissionDenied
    if item.status != "DONE":
        messages.error(request, "Report abhi tayyar nahi.")
        return redirect("lab:list")
    return render(request, "lab/report.html", {"o": item})
