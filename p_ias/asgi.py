# p_ias/asgi.py
import os
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.core.asgi import get_asgi_application
import alerts.routing
import mlpredictor.routing

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "p_ias.settings")

django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(
            # include both apps’ websocket patterns
            alerts.routing.websocket_urlpatterns +
            mlpredictor.routing.websocket_urlpatterns
        )
    ),
})
