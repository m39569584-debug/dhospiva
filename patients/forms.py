from django import forms
from .models import Patient, PatientDocument
from .access import get_accessible_hospitals, get_accessible_branches


class PatientForm(forms.ModelForm):

    class Meta:
        model = Patient
        exclude = [
            "mr_number",
            "created_by",
            "created_at",
            "updated_at",
        ]

        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
            "allergies": forms.Textarea(attrs={"rows": 3}),
            "chronic_conditions": forms.Textarea(attrs={"rows": 3}),
            "medical_notes": forms.Textarea(attrs={"rows": 4}),
            "address": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user and user.is_superuser:
            from hospitals.models import Hospital, Branch
            self.fields["hospital"].queryset = Hospital.objects.all()
            self.fields["branch"].queryset = Branch.objects.all()

        elif user and user.is_authenticated:
            self.fields["hospital"].queryset = get_accessible_hospitals(user)
            self.fields["branch"].queryset = get_accessible_branches(user)

        else:
            self.fields["hospital"].queryset = self.fields["hospital"].queryset.none()
            self.fields["branch"].queryset = self.fields["branch"].queryset.none()

        for field in self.fields.values():
            existing = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (existing + " form-control").strip()

        self.fields["hospital"].required = True
        self.fields["phone"].required = True
        self.fields["first_name"].required = True


class PatientDocumentForm(forms.ModelForm):

    class Meta:
        model = PatientDocument
        fields = ["document_type", "title", "file", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
