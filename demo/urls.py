from django.urls import path

from . import views

app_name = "demo"

urlpatterns = [
    path("", views.demo_page, name="page"),
    path("chat/", views.chat, name="chat"),
]
