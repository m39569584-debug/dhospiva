from django.contrib import admin
from .models import Patient, PatientDocument


class PatientDocumentInline(admin.TabularInline):
    model = PatientDocument
    extra = 0


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = (
        "mr_number", "first_name", "last_name", "phone",
        "cnic", "hospital", "is_active", "created_at"
    )
    list_filter = ("hospital", "gender", "blood_group", "is_active")
    search_fields = (
        "mr_number", "first_name", "last_name", "phone", "cnic", "email"
    )
    readonly_fields = ("mr_number", "created_at", "updated_at")
    inlines = [PatientDocumentInline]
    date_hierarchy = "created_at"


@admin.register(PatientDocument)
class PatientDocumentAdmin(admin.ModelAdmin):
    list_display = ("patient", "document_type", "title", "uploaded_at")
    list_filter = ("document_type", "uploaded_at")
    search_fields = ("patient__mr_number", "patient__first_name", "title")
