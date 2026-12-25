from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Hospital(models.Model):
    name = models.CharField(max_length=200)
    hospital_code = models.CharField(max_length=30, unique=True)
    license_number = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    city = models.CharField(max_length=100)
    province = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default="Pakistan")
    currency = models.CharField(max_length=10, default="PKR")
    timezone = models.CharField(max_length=60, default="Asia/Karachi")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Branch(models.Model):
    hospital = models.ForeignKey(
        Hospital,
        on_delete=models.CASCADE,
        related_name="branches"
    )
    name = models.CharField(max_length=150)
    branch_code = models.CharField(max_length=30)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField()
    city = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["hospital", "branch_code"],
                name="unique_hospital_branch_code"
            )
        ]

    def __str__(self):
        return f"{self.hospital.name} - {self.name}"


class Department(models.Model):
    hospital = models.ForeignKey(
        Hospital,
        on_delete=models.CASCADE,
        related_name="departments"
    )
    branch = models.ForeignKey(
        Branch,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="departments"
    )
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=30)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["hospital", "code"],
                name="unique_hospital_department_code"
            )
        ]

    def clean(self):
        if self.branch and self.branch.hospital_id != self.hospital_id:
            raise ValidationError(
                "Department branch must belong to the same hospital."
            )

    def __str__(self):
        return f"{self.hospital.name} - {self.name}"


class HospitalMembership(models.Model):

    class Role(models.TextChoices):
        HOSPITAL_ADMIN = "HOSPITAL_ADMIN", "Hospital Admin"
        DOCTOR = "DOCTOR", "Doctor"
        NURSE = "NURSE", "Nurse"
        RECEPTIONIST = "RECEPTIONIST", "Receptionist"
        PHARMACIST = "PHARMACIST", "Pharmacist"
        LAB_TECHNICIAN = "LAB_TECHNICIAN", "Lab Technician"
        RADIOLOGY_TECHNICIAN = "RADIOLOGY_TECHNICIAN", "Radiology Technician"
        ACCOUNTANT = "ACCOUNTANT", "Accountant"
        HR_MANAGER = "HR_MANAGER", "HR Manager"
        PATIENT = "PATIENT", "Patient"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hospital_memberships"
    )
    hospital = models.ForeignKey(
        Hospital,
        on_delete=models.CASCADE,
        related_name="memberships"
    )
    branch = models.ForeignKey(
        Branch,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="memberships"
    )
    role = models.CharField(
        max_length=30,
        choices=Role.choices
    )
    permissions = models.JSONField(default=dict, blank=True)
    can_access_all_branches = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "hospital"],
                name="unique_user_hospital_membership"
            )
        ]

    def clean(self):
        if self.branch and self.branch.hospital_id != self.hospital_id:
            raise ValidationError(
                "Membership branch must belong to the same hospital."
            )

    def __str__(self):
        return f"{self.user.username} - {self.hospital.name} - {self.role}"
