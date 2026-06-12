from django.urls import path
from .views import (
    BookingRequestView, UserBookingListView, 
    AgentBookingListView, BookingStatusUpdateView,
    UserCancelBookingView
)

urlpatterns = [
    path('request/', BookingRequestView.as_view(), name='booking-request'),
    path('my-visits/', UserBookingListView.as_view(), name='user-bookings'),
    path('my-visits/cancel/<int:booking_id>/', UserCancelBookingView.as_view(), name='user-booking-cancel'),
    path('agent/leads/', AgentBookingListView.as_view(), name='agent-bookings'),
    path('update-status/<int:booking_id>/', BookingStatusUpdateView.as_view(), name='booking-status-update'),
]
