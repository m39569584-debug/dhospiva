from django.db import models
from hospitals.models import Hospital
from patients.models import Patient


class Bed(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    ward = models.CharField(max_length=80)
    number = models.CharField(max_length=20)

    class Meta:
        ordering = ["ward", "number"]
        unique_together = ("hospital", "ward", "number")

    def __str__(self):
        return f"{self.ward} - Bed {self.number}"


class Admission(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.PROTECT)
    bed = models.ForeignKey(Bed, on_delete=models.PROTECT)
    admitted_at = models.DateTimeField(auto_now_add=True)
    discharged_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["bed"], condition=models.Q(discharged_at__isnull=True), name="one_patient_per_bed"),
            models.UniqueConstraint(fields=["patient"], condition=models.Q(discharged_at__isnull=True), name="one_active_admission"),
        ]
