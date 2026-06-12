"""
ASGI config for realstatebackend project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application

# 1. Set environment variable first
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'realstatebackend.settings')

# 2. Get standard HTTP ASGI application first to initialize Django models
django_asgi_app = get_asgi_application()

# 3. Import Channels components AFTER Django is fully initialized
from channels.routing import ProtocolTypeRouter, URLRouter
from chat.middleware import JWTAuthMiddleware
import chat.routing

application = ProtocolTypeRouter({
    # Standard HTTP requests routed to Django's WSGI-like ASGI handler
    "http": django_asgi_app,
    
    # WebSocket requests routed to Channels with custom SimpleJWT Auth Middleware
    "websocket": JWTAuthMiddleware(
        URLRouter(
            chat.routing.websocket_urlpatterns
        )
    ),
})
