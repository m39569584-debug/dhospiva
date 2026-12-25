from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import F
from django.shortcuts import render, redirect
from django.utils import timezone

from patients.access import get_active_memberships
from .models import Medicine, Dispense


class DispenseForm(forms.Form):
    medicine = forms.ModelChoiceField(queryset=Medicine.objects.none())
    quantity = forms.IntegerField(min_value=1)


@login_required
def pharmacy(request):
    medicines = Medicine.objects.all()
    if not request.user.is_superuser:
        ids = [m.hospital_id for m in get_active_memberships(request.user) if m.role in ("HOSPITAL_ADMIN", "PHARMACIST")]
        if not ids:
            raise PermissionDenied
        medicines = medicines.filter(hospital_id__in=ids)
    form = DispenseForm(request.POST or None)
    form.fields["medicine"].queryset = medicines.filter(quantity__gt=0, expiry_date__gte=timezone.localdate())
    if request.method == "POST" and form.is_valid():
        item, qty = form.cleaned_data["medicine"], form.cleaned_data["quantity"]
        with transaction.atomic():
            done = Medicine.objects.filter(pk=item.pk, quantity__gte=qty).update(quantity=F("quantity") - qty)
            if done:
                Dispense.objects.create(medicine=item, quantity=qty, total=qty * item.price, given_by=request.user)
        if done:
            messages.success(request, f"Medicine di gayi. Total Rs. {qty * item.price}")
            return redirect("pharmacy:list")
        form.add_error("quantity", "Itna stock mojood nahi.")
    return render(request, "pharmacy/list.html", {"form": form, "items": medicines.order_by("name")})
