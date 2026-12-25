from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404

from hospitals.models import Hospital, HospitalMembership
from patients.access import get_active_memberships

User = get_user_model()
ROLES = [r for r in HospitalMembership.Role.choices if r[0] != "PATIENT"]


def my_hospitals(user):
    if user.is_superuser:
        return Hospital.objects.all()
    ids = [m.hospital_id for m in get_active_memberships(user) if m.role == "HOSPITAL_ADMIN"]
    if not ids:
        raise PermissionDenied
    return Hospital.objects.filter(pk__in=ids)


class StaffForm(forms.Form):
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=100, label="Full name")
    password = forms.CharField(widget=forms.PasswordInput, help_text="Kam az kam 8 huroof.")
    hospital = forms.ModelChoiceField(queryset=Hospital.objects.none())
    role = forms.ChoiceField(choices=ROLES)

    def clean_username(self):
        name = self.cleaned_data["username"].strip()
        if User.objects.filter(username__iexact=name).exists():
            raise ValidationError("Ye username pehle se mojood hai.")
        return name

    def clean(self):
        data = super().clean()
        if data.get("password"):
            try:
                validate_password(data["password"])
            except ValidationError as err:
                self.add_error("password", err)
        return data


@login_required
def staff_list(request):
    hospitals = my_hospitals(request.user)
    form = StaffForm(request.POST or None)
    form.fields["hospital"].queryset = hospitals
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        with transaction.atomic():
            user = User.objects.create_user(username=d["username"], password=d["password"], first_name=d["first_name"])
            HospitalMembership.objects.create(user=user, hospital=d["hospital"], role=d["role"], can_access_all_branches=True)
        messages.success(request, "Staff account ban gaya.")
        return redirect("staff:list")
    members = (HospitalMembership.objects.filter(hospital__in=hospitals)
               .select_related("user", "hospital").order_by("hospital__name", "user__username"))
    return render(request, "staff/list.html", {"form": form, "members": members})


@login_required
def toggle(request, pk):
    member = get_object_or_404(HospitalMembership.objects.filter(hospital__in=my_hospitals(request.user)), pk=pk)
    if request.method == "POST":
        if member.user_id == request.user.id:
            messages.error(request, "Aap apna hi account band nahi kar sakte.")
        else:
            member.is_active = not member.is_active
            member.save()
    return redirect("staff:list")
