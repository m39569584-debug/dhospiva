from django.urls import path
from . import views

app_name = "lab"
urlpatterns = [
    path("", views.lab_list, name="list"),
    path("<int:pk>/result/", views.enter_result, name="result"),
    path("<int:pk>/report/", views.report, name="report"),
]
