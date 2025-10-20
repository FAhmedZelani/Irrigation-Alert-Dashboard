from django.urls import path
from . import views
from .views import alerts_dashboard, api_data

urlpatterns = [
    path('', alerts_dashboard, name='alerts_dashboard'),
    path('api/data/', views.api_data, name='api_data'),  # new endpoint

]
