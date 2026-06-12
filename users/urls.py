from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import RegisterView, LoginView, ApproveAgentView, PendingAgentsView, RejectAgentView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('agents/pending/', PendingAgentsView.as_view(), name='pending-agents'),
    path('agents/<int:user_id>/approve/', ApproveAgentView.as_view(), name='approve-agent'),
    path('agents/<int:user_id>/reject/', RejectAgentView.as_view(), name='reject-agent'),
]
