# mlpredictor/routing.py
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r"^ws/mlpredictor/$", consumers.PredictorConsumer.as_asgi()),
]
