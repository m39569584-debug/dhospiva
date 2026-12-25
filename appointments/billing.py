from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from .models import Receipt
from .views import visible


@login_required
def receipt(request, pk):
    item = get_object_or_404(visible(request.user), pk=pk)
    record = Receipt.objects.filter(appointment=item).first()
    if record is None and item.status == "CANCELLED":
        messages.error(request, "Cancelled appointment ki fee nahi li ja sakti.")
        return redirect("appointments:list")
    if request.method == "POST":
        Receipt.objects.get_or_create(appointment=item, defaults={"amount": item.doctor.fee, "received_by": request.user})
        return redirect("appointments:receipt", pk=item.pk)
    return render(request, "appointments/receipt.html", {"a": item, "r": record})
