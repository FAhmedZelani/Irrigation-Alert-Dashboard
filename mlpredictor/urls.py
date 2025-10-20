# mlpredictor/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="mlpredictor-home"),
    path("predict_api/", views.predict_api, name="predict_api"),  # if you still want the HTTP API
]
