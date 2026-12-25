from . import billing
from django.urls import path
from . import views, opd

app_name = "appointments"
urlpatterns = [
    path("", views.appointment_list, name="list"),
    path("history/<int:pk>/", opd.history, name="history"),
    path("<int:pk>/checkup/", opd.checkup, name="checkup"),
    path("<int:pk>/slip/", opd.slip, name="slip"),
    path("<int:pk>/receipt/", billing.receipt, name="receipt"),
    path("<int:pk>/<str:status>/", views.set_status, name="status"),
]
