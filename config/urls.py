from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("", include("core.urls")),
    path("patients/", include("patients.urls")),
    path("appointments/", include("appointments.urls")),
    path("doctors/", include("doctors.urls")),
    path("ipd/", include("ipd.urls")),
    path("pharmacy/", include("pharmacy.urls")),
    path("lab/", include("lab.urls")),
    path("billing/", include("billing.urls")),
    path("reports/", include("reports.urls")),
    path("reminders/", include("reminders.urls")),
    path("staff/", include("staff.urls")),
    path("admin/", admin.site.urls),
]

from django.conf import settings
from django.conf.urls.static import static
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
