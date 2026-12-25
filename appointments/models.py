from django.conf import settings
from django.db import models
from patients.models import Patient
from doctors.models import Doctor

class Appointment(models.Model):
    STATUS = [("WAITING", "Waiting"), ("DONE", "Done"), ("CANCELLED", "Cancelled")]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="appointments")
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT, related_name="appointments")
    date = models.DateField()
    time = models.TimeField()
    token = models.PositiveIntegerField(editable=False)
    status = models.CharField(max_length=12, choices=STATUS, default="WAITING")

    class Meta:
        ordering = ["date", "token"]

    def save(self, *args, **kwargs):
        if not self.token:
            last = Appointment.objects.filter(date=self.date, patient__hospital=self.patient.hospital).aggregate(m=models.Max("token"))["m"]
            self.token = (last or 0) + 1
        super().save(*args, **kwargs)


class Consultation(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name="consultation")
    blood_pressure = models.CharField("Blood pressure", max_length=15, blank=True)
    temperature = models.DecimalField("Temperature (F)", max_digits=4, decimal_places=1, null=True, blank=True)
    weight = models.DecimalField("Weight (kg)", max_digits=5, decimal_places=1, null=True, blank=True)
    symptoms = models.TextField(blank=True)
    diagnosis = models.TextField()
    prescription = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Receipt(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.PROTECT, related_name="receipt")
    amount = models.PositiveIntegerField()
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    paid_at = models.DateTimeField(auto_now_add=True)
