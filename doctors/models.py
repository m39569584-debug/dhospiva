from django.db import models
from hospitals.models import Hospital

class Department(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ("hospital", "name")

    def __str__(self):
        return f"{self.name} ({self.hospital})"

class Doctor(models.Model):
    name = models.CharField(max_length=120)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    phone = models.CharField(max_length=20, blank=True)
    fee = models.PositiveIntegerField("Fee (Rs.)", default=0)

    def __str__(self):
        return self.name
