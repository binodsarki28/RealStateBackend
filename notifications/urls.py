from django.urls import path
from . import views

urlpatterns = [
    path('devices/', views.FCMDeviceRegisterView.as_view(), name='fcm-device-register'),
    path('', views.NotificationListView.as_view(), name='notification-list'),
    path('<int:notification_id>/read/', views.NotificationMarkReadView.as_view(), name='notification-mark-read'),
    path('read-all/', views.NotificationMarkAllReadView.as_view(), name='notification-mark-all-read'),
]
