from django.contrib import admin
from .models import Bed, Admission

admin.site.register([Bed, Admission])
