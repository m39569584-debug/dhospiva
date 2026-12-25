from django.contrib import admin
from .models import Medicine, Dispense

admin.site.register([Medicine, Dispense])
