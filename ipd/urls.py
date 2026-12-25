from django.urls import path
from . import views

app_name = "ipd"
urlpatterns = [
    path("", views.admissions, name="list"),
    path("<int:pk>/discharge/", views.discharge, name="discharge"),
]
