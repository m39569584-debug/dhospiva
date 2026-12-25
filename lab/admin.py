from django.contrib import admin
from .models import LabTest, LabOrder

admin.site.register([LabTest, LabOrder])
