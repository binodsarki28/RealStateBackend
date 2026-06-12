from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.tokens import AccessToken
from django.contrib.auth import get_user_model
from urllib.parse import parse_qs

User = get_user_model()

@database_sync_to_async
def get_user(user_id):
    try:
        return User.objects.get(id=user_id)
    except User.DoesNotExist:
        return AnonymousUser()

class JWTAuthMiddleware:
    """
    Custom middleware to authenticate WebSocket connections using Simple JWT.
    Expects token to be passed in the query string:
    ws://127.0.0.1:8000/ws/chat/?token=<JWT_TOKEN>
    """
    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        # Default user is Anonymous
        scope['user'] = AnonymousUser()
        
        # Get query string and parse it
        query_string = scope.get('query_string', b'').decode('utf-8')
        query_params = parse_qs(query_string)
        
        token = query_params.get('token', [None])[0]
        
        if token:
            try:
                # Validate the JWT token and extract user id
                access_token = AccessToken(token)
                user_id = access_token['user_id']
                # Fetch user from db
                scope['user'] = await get_user(user_id)
            except Exception:
                # Invalid or expired token, leave as AnonymousUser
                pass
                
        return await self.inner(scope, receive, send)
