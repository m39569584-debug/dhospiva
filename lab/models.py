from django.conf import settings
from django.db import models
from hospitals.models import Hospital
from patients.models import Patient


class LabTest(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    name = models.CharField(max_length=150)
    price = models.PositiveIntegerField("Price (Rs.)", default=0)
    normal_range = models.CharField(max_length=120, blank=True)

    class Meta:
        unique_together = ("hospital", "name")
        ordering = ["name"]

    def __str__(self):
        return self.name


class LabOrder(models.Model):
    STATUS = [("ORDERED", "Pending"), ("DONE", "Report ready")]
    patient = models.ForeignKey(Patient, on_delete=models.PROTECT)
    test = models.ForeignKey(LabTest, on_delete=models.PROTECT)
    status = models.CharField(max_length=10, choices=STATUS, default="ORDERED")
    result = models.TextField(blank=True)
    ordered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="lab_orders")
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
