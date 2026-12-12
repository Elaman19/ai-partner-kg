from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("services/<slug:slug>/", views.service_detail, name="service"),
    path("for/<slug:slug>/", views.niche_detail, name="niche"),
    path("privacy/", views.privacy, name="privacy"),
]
