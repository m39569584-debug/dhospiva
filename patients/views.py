from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from .models import Patient
from .forms import PatientForm, PatientDocumentForm
from .access import get_patient_queryset


@login_required
def patient_list(request):
    query = request.GET.get("q", "").strip()

    patients = get_patient_queryset(request.user).select_related(
        "hospital", "branch"
    ).order_by("-created_at")

    if query:
        patients = patients.filter(
            Q(mr_number__icontains=query) |
            Q(first_name__icontains=query) |
            Q(middle_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(phone__icontains=query) |
            Q(cnic__icontains=query)
        )

    page_obj = Paginator(patients, 20).get_page(
        request.GET.get("page")
    )

    return render(request, "patients/patient_list.html", {
        "page_obj": page_obj,
        "patients": page_obj,
        "query": query,
    })


@login_required
def patient_create(request):
    form = PatientForm(
        request.POST or None,
        user=request.user
    )

    if request.method == "POST" and form.is_valid():
        patient = form.save(commit=False)
        patient.created_by = request.user
        patient.save()

        messages.success(request, "Patient registered successfully.")
        return redirect("patients:patient_detail", pk=patient.pk)

    return render(request, "patients/patient_form.html", {
        "form": form,
        "title": "Register New Patient",
    })


@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(
        get_patient_queryset(request.user).select_related(
            "hospital", "branch"
        ),
        pk=pk
    )

    return render(request, "patients/patient_detail.html", {
        "patient": patient,
        "documents": patient.documents.all(),
        "document_form": PatientDocumentForm(),
    })


@login_required
def patient_update(request, pk):
    patient = get_object_or_404(
        get_patient_queryset(request.user),
        pk=pk
    )

    form = PatientForm(
        request.POST or None,
        instance=patient,
        user=request.user
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Patient record updated successfully.")
        return redirect("patients:patient_detail", pk=patient.pk)

    return render(request, "patients/patient_form.html", {
        "form": form,
        "patient": patient,
        "title": "Update Patient",
    })


@login_required
def patient_document_upload(request, pk):
    patient = get_object_or_404(
        get_patient_queryset(request.user),
        pk=pk
    )

    if request.method == "POST":
        form = PatientDocumentForm(request.POST, request.FILES)

        if form.is_valid():
            document = form.save(commit=False)
            document.patient = patient
            document.uploaded_by = request.user
            document.save()
            messages.success(request, "Document uploaded successfully.")
        else:
            messages.error(request, "Please check the document form.")

    return redirect("patients:patient_detail", pk=patient.pk)
