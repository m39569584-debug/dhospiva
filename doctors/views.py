from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from patients.access import get_accessible_hospitals
from .models import Department, Doctor

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ["hospital", "name"]

class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ["name", "department", "phone", "fee"]

@login_required
def doctor_list(request):
    hospitals = get_accessible_hospitals(request.user)
    departments = Department.objects.filter(hospital__in=hospitals)
    kind = request.POST.get("kind")
    dep = DepartmentForm(request.POST if kind == "department" else None, prefix="dep")
    doc = DoctorForm(request.POST if kind == "doctor" else None, prefix="doc")
    dep.fields["hospital"].queryset = hospitals
    doc.fields["department"].queryset = departments
    for form in (dep, doc):
        if form.is_bound and form.is_valid():
            form.save()
            messages.success(request, "Saved.")
            return redirect("doctors:list")
    doctors = Doctor.objects.filter(department__in=departments).select_related("department")
    return render(request, "doctors/list.html", {"dep": dep, "doc": doc, "doctors": doctors})
