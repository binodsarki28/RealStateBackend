from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsAdmin
from django.contrib.auth import get_user_model
from properties.models import Property, PropertyAnalytics
from bookings.models import Booking
from django.db.models import Count, Sum
from datetime import datetime, timedelta

User = get_user_model()

class AdminDashboardStatsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        total_users = User.objects.filter(role='USER').count()
        total_agents = User.objects.filter(role='AGENT').count()
        total_properties = Property.objects.count()
        total_bookings = Booking.objects.count()

        pending_agents = User.objects.filter(role='AGENT', is_approved=False).count()
        pending_bookings = Booking.objects.filter(status='PENDING').count()
        featured_properties = Property.objects.filter(is_featured=True).count()
        
        # Calculate total views from analytics
        total_views = PropertyAnalytics.objects.aggregate(total=Sum('views_count'))['total'] or 0
        total_saves = PropertyAnalytics.objects.aggregate(total=Sum('saves_count'))['total'] or 0

        # Properties by type
        prop_types = Property.objects.values('property_type').annotate(count=Count('id'))
        properties_by_type = {item['property_type']: item['count'] for item in prop_types}

        # Bookings by status
        booking_stats = Booking.objects.values('status').annotate(count=Count('id'))
        bookings_by_status = {item['status']: item['count'] for item in booking_stats}

        # Recent users/agents registered (last 7 days)
        last_week = datetime.now() - timedelta(days=7)
        recent_users = User.objects.filter(date_joined__gte=last_week).values('id', 'username', 'email', 'role', 'date_joined')

        return Response({
            "total_users": total_users,
            "total_agents": total_agents,
            "total_properties": total_properties,
            "total_bookings": total_bookings,
            "pending_agents": pending_agents,
            "pending_bookings": pending_bookings,
            "featured_properties": featured_properties,
            "total_views": total_views,
            "total_saves": total_saves,
            "properties_by_type": properties_by_type,
            "bookings_by_status": bookings_by_status,
            "recent_registrations": list(recent_users)
        }, status=status.HTTP_200_OK)
