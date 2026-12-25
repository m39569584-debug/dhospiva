from django.conf import settings
from django.db import models
from hospitals.models import Hospital


class Medicine(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    name = models.CharField(max_length=150)
    quantity = models.PositiveIntegerField(default=0)
    price = models.PositiveIntegerField("Price (Rs.)", default=0)
    expiry_date = models.DateField()

    def __str__(self):
        return f"{self.name} (stock {self.quantity}, exp {self.expiry_date})"


class Dispense(models.Model):
    medicine = models.ForeignKey(Medicine, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    given_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
