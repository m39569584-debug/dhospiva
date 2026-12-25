import uuid
from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from hospitals.models import Hospital, Branch


class Patient(models.Model):

    class Gender(models.TextChoices):
        MALE = "MALE", "Male"
        FEMALE = "FEMALE", "Female"
        OTHER = "OTHER", "Other"
        NOT_SPECIFIED = "NOT_SPECIFIED", "Prefer not to say"

    class BloodGroup(models.TextChoices):
        A_POS = "A+", "A+"
        A_NEG = "A-", "A-"
        B_POS = "B+", "B+"
        B_NEG = "B-", "B-"
        AB_POS = "AB+", "AB+"
        AB_NEG = "AB-", "AB-"
        O_POS = "O+", "O+"
        O_NEG = "O-", "O-"
        UNKNOWN = "UNKNOWN", "Unknown"

    hospital = models.ForeignKey(
        Hospital, on_delete=models.PROTECT, related_name="patients"
    )
    branch = models.ForeignKey(
        Branch, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="patients"
    )

    mr_number = models.CharField(max_length=30, editable=False)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)

    gender = models.CharField(
        max_length=20, choices=Gender.choices,
        default=Gender.NOT_SPECIFIED
    )
    date_of_birth = models.DateField(null=True, blank=True)
    blood_group = models.CharField(
        max_length=10, choices=BloodGroup.choices,
        default=BloodGroup.UNKNOWN
    )

    cnic = models.CharField(max_length=15, blank=True, null=True)
    phone = models.CharField(max_length=20)
    alternate_phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)

    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    province = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=15, blank=True)
    country = models.CharField(max_length=100, default="Pakistan")

    next_of_kin_name = models.CharField(max_length=200, blank=True)
    next_of_kin_relation = models.CharField(max_length=100, blank=True)
    next_of_kin_phone = models.CharField(max_length=20, blank=True)

    emergency_contact_name = models.CharField(max_length=200, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    emergency_contact_relation = models.CharField(max_length=100, blank=True)

    allergies = models.TextField(blank=True)
    chronic_conditions = models.TextField(blank=True)
    medical_notes = models.TextField(blank=True)
    tags = models.JSONField(default=list, blank=True)

    is_active = models.BooleanField(default=True)
    is_deceased = models.BooleanField(default=False)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="registered_patients"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["hospital", "mr_number"],
                name="unique_patient_mr_per_hospital"
            ),
            models.UniqueConstraint(
                fields=["hospital", "cnic"],
                condition=models.Q(cnic__isnull=False) & ~models.Q(cnic=""),
                name="unique_patient_cnic_per_hospital"
            ),
        ]
        indexes = [
            models.Index(fields=["hospital", "first_name", "last_name"]),
            models.Index(fields=["hospital", "phone"]),
            models.Index(fields=["hospital", "cnic"]),
            models.Index(fields=["hospital", "created_at"]),
        ]

    def save(self, *args, **kwargs):
        if not self.mr_number:
            self.mr_number = "HSP-" + uuid.uuid4().hex[:12].upper()
        if self.cnic == "":
            self.cnic = None
        super().save(*args, **kwargs)

    def clean(self):
        if self.branch_id and self.branch.hospital_id != self.hospital_id:
            raise ValidationError("Patient branch must belong to the selected hospital.")

    @property
    def full_name(self):
        return " ".join(
            part for part in [self.first_name, self.middle_name, self.last_name]
            if part
        )

    def __str__(self):
        return f"{self.mr_number} - {self.full_name}"


class PatientDocument(models.Model):
    class DocumentType(models.TextChoices):
        CNIC = "CNIC", "CNIC"
        PASSPORT = "PASSPORT", "Passport"
        INSURANCE = "INSURANCE", "Insurance"
        REPORT = "REPORT", "Medical Report"
        OTHER = "OTHER", "Other"

    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="documents"
    )
    document_type = models.CharField(
        max_length=20, choices=DocumentType.choices, default=DocumentType.OTHER
    )
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to="patients/documents/%Y/%m/")
    notes = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.patient.mr_number} - {self.title}"
