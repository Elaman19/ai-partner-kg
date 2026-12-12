from django.urls import path

from . import views

app_name = "audit"

urlpatterns = [
    path("", views.audit_page, name="page"),
    path("result/", views.audit_result, name="result"),
    path("plan/", views.audit_plan, name="plan"),
]
