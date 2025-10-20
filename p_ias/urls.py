from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('db/', include('monitoring.urls')),  # Basic dashboard
    path('alerts/', include('alerts.urls')),
    path('', include('mlpredictor.urls')),
    

]

