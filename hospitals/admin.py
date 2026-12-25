from django.contrib import admin

# Register your models here.

from django.contrib import admin
from .models import Hospital, Branch, HospitalMembership

admin.site.register([Hospital, Branch, HospitalMembership])
