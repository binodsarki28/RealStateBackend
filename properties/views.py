from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import generics
from rest_framework.pagination import PageNumberPagination
from django.db import transaction
from .models import (
    Property, PropertyFeature, ViewTracking, PropertyAnalytics,
    PropertyImage, PropertyVideo, Favorite
)
from .serializers import (
    PropertySerializer, PropertyCreateUpdateSerializer, PropertyFeatureSerializer
)
from .filters import PropertyFilter
from django.db.models import Q, Avg
from users.permissions import IsAgent, IsAdmin
from utils.cloudinary_utils import upload_image, upload_video, upload_360_image
import json
from notifications.utils import send_push_notification

class PropertyPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

class PropertyListView(generics.ListAPIView):
    queryset = Property.objects.all().order_by('-created_at')
    serializer_class = PropertySerializer
    permission_classes = [AllowAny]
    pagination_class = PropertyPagination
    filterset_class = PropertyFilter
    search_fields = ['title', 'description', 'location__city', 'location__area', 'location__full_address']
    ordering_fields = ['price', 'created_at']

class PropertyCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAgent]

    def post(self, request):
        # Don't use .copy() on multipart data with files!
        data = request.data
        
        # Create a dictionary for the serializer
        serializer_data = {}
        for key, value in data.items():
            if key in ['location', 'specification', 'feature_ids'] and isinstance(value, str):
                try:
                    serializer_data[key] = json.loads(value)
                except json.JSONDecodeError:
                    serializer_data[key] = value # let serializer handle validation
            else:
                serializer_data[key] = value

        serializer = PropertyCreateUpdateSerializer(data=serializer_data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    # Handle 360 Tour
                    tour_file = request.FILES.get('tour_file')
                    if tour_file:
                        tour_url = upload_360_image(tour_file)
                        serializer.validated_data['tour_link_360'] = tour_url

                    property_obj = serializer.save(owner=request.user)

                    # Auto-populate contact number from agent if missing
                    if not property_obj.contact_number:
                        property_obj.contact_number = request.user.phone_number
                        property_obj.save()

                    # Handle Multiple Images
                    images = request.FILES.getlist('images')
                    for index, img in enumerate(images):
                        url = upload_image(img)
                        if url:
                            PropertyImage.objects.create(property=property_obj, image_url=url, is_main=(index == 0))

                    # Handle Multiple Videos
                    videos = request.FILES.getlist('videos')
                    for vid in videos:
                        url = upload_video(vid)
                        if url:
                            PropertyVideo.objects.create(property=property_obj, video_url=url)

                return Response({
                    "message": "Property created successfully",
                    "property": PropertySerializer(property_obj).data
                }, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({
                    "message": f"An error occurred: {str(e)}"
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PropertyDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, property_id):
        try:
            instance = Property.objects.get(id=property_id)
        except Property.DoesNotExist:
            return Response({
                "message": "Property not found"
            }, status=status.HTTP_404_NOT_FOUND)

        analytics, _ = PropertyAnalytics.objects.get_or_create(property=instance)
        analytics.views_count += 1
        analytics.save()

        user = request.user if request.user.is_authenticated else None
        ViewTracking.objects.create(property=instance, user=user, ip_address=request.META.get('REMOTE_ADDR'))

        serializer = PropertySerializer(instance, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

class PropertyUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, property_id):
        try:
            instance = Property.objects.get(id=property_id, owner=request.user)
        except Property.DoesNotExist:
            return Response({
                "message": "Property not found or you don't have permission"
            }, status=status.HTTP_404_NOT_FOUND)

        # Track original price and status to check for updates
        original_price = instance.price
        original_status = instance.status

        data = request.data
        serializer_data = {}
        for key, value in data.items():
            if key in ['location', 'specification', 'feature_ids'] and isinstance(value, str):
                try:
                    serializer_data[key] = json.loads(value)
                except json.JSONDecodeError:
                    serializer_data[key] = value
            else:
                serializer_data[key] = value

        serializer = PropertyCreateUpdateSerializer(instance, data=serializer_data, partial=True)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    tour_file = request.FILES.get('tour_file')
                    if tour_file:
                        instance.tour_link_360 = upload_360_image(tour_file)

                    property_obj = serializer.save()

                    images = request.FILES.getlist('images')
                    for img in images:
                        url = upload_image(img)
                        if url:
                            PropertyImage.objects.create(property=property_obj, image_url=url)

                    videos = request.FILES.getlist('videos')
                    for vid in videos:
                        url = upload_video(vid)
                        if url:
                            PropertyVideo.objects.create(property=property_obj, video_url=url)

                    # Trigger Push Notification to users who have favorited this property
                    new_price = property_obj.price
                    new_status = property_obj.status

                    # 1. Detect Price Drop
                    if new_price < original_price:
                        favorites = Favorite.objects.filter(property=property_obj)
                        for fav in favorites:
                            try:
                                send_push_notification(
                                    user=fav.user,
                                    title="Price Drop Alert! 📉",
                                    body=f"Great news! '{property_obj.title}' has dropped in price from {property_obj.currency} {original_price} to {property_obj.currency} {new_price}!",
                                    notification_type="PRICE_DROP",
                                    data={"property_id": property_obj.id}
                                )
                            except Exception as pe:
                                print(f"Error sending price drop push notification: {pe}")

                    # 2. Detect Status Change (e.g. Sold / Rented)
                    elif new_status != original_status:
                        favorites = Favorite.objects.filter(property=property_obj)
                        for fav in favorites:
                            try:
                                send_push_notification(
                                    user=fav.user,
                                    title="Property Status Update! 🏠",
                                    body=f"'{property_obj.title}' is now {new_status.lower()}.",
                                    notification_type="PRICE_DROP", # Uses PRICE_DROP for deep-link navigation
                                    data={"property_id": property_obj.id}
                                )
                            except Exception as pe:
                                print(f"Error sending status change push notification: {pe}")

                return Response({
                    "message": "Property updated successfully",
                    "property": PropertySerializer(property_obj).data
                }, status=status.HTTP_200_OK)
            except Exception as e:
                return Response({
                    "message": f"An error occurred: {str(e)}"
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PropertyDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, property_id):
        try:
            if request.user.role == 'ADMIN':
                instance = Property.objects.get(id=property_id)
            else:
                instance = Property.objects.get(id=property_id, owner=request.user)
        except Property.DoesNotExist:
            return Response({
                "message": "Property not found or you don't have permission"
            }, status=status.HTTP_404_NOT_FOUND)

        instance.delete()
        return Response({
            "message": "Property deleted successfully"
        }, status=status.HTTP_200_OK)

class PropertyFeatureListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        features = PropertyFeature.objects.all()
        serializer = PropertyFeatureSerializer(features, many=True)
        return Response({
            "message": "Features fetched successfully",
            "features": serializer.data
        }, status=status.HTTP_200_OK)

class AgentPropertyListView(generics.ListAPIView):
    serializer_class = PropertySerializer
    permission_classes = [IsAuthenticated, IsAgent]
    pagination_class = PropertyPagination

    def get_queryset(self):
        return Property.objects.filter(owner=self.request.user).order_by('-created_at')

class SearchSuggestionsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        query = request.query_params.get('q', '')
        if len(query) < 2:
            return Response({"suggestions": []})

        # Get unique cities and areas matching the query
        from .models import PropertyLocation
        cities = PropertyLocation.objects.filter(city__icontains=query).values_list('city', flat=True).distinct()[:5]
        areas = PropertyLocation.objects.filter(area__icontains=query).values_list('area', flat=True).distinct()[:5]
        
        suggestions = list(set(list(cities) + list(areas)))
        return Response({
            "suggestions": suggestions
        }, status=status.HTTP_200_OK)

        suggestions = list(set(list(cities) + list(areas)))
        return Response({
            "suggestions": suggestions
        }, status=status.HTTP_200_OK)

class ToggleFavoriteView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, property_id):
        try:
            property_obj = Property.objects.get(id=property_id)
        except Property.DoesNotExist:
            return Response({
                "message": "Property not found"
            }, status=status.HTTP_404_NOT_FOUND)

        favorite, created = Favorite.objects.get_or_create(user=request.user, property=property_obj)
        
        if not created:
            favorite.delete()
            # Update analytics
            analytics, _ = PropertyAnalytics.objects.get_or_create(property=property_obj)
            if analytics.saves_count > 0:
                analytics.saves_count -= 1
                analytics.save()
            return Response({"message": "Removed from favorites", "is_favorited": False}, status=status.HTTP_200_OK)
        
        # Update analytics
        analytics, _ = PropertyAnalytics.objects.get_or_create(property=property_obj)
        analytics.saves_count += 1
        analytics.save()
        
        return Response({"message": "Added to favorites", "is_favorited": True}, status=status.HTTP_201_CREATED)

class FavoriteListView(generics.ListAPIView):
    serializer_class = PropertySerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PropertyPagination

    def get_queryset(self):
        return Property.objects.filter(favorited_by__user=self.request.user).order_by('-favorited_by__created_at')

class PropertyInsightsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, property_id):
        try:
            property_obj = Property.objects.get(id=property_id)
        except Property.DoesNotExist:
            return Response({"message": "Property not found"}, status=status.HTTP_404_NOT_FOUND)

        # 1. Calculate Area Average
        city = property_obj.location.city
        area = property_obj.location.area
        prop_type = property_obj.property_type
        
        # Get average price for same type in the same city
        avg_price = Property.objects.filter(
            location__city=city, 
            property_type=prop_type
        ).aggregate(Avg('price'))['price__avg'] or property_obj.price

        # 2. Compare Prices
        price_diff_percent = ((property_obj.price - avg_price) / avg_price) * 100
        
        market_label = "Fair Price"
        if price_diff_percent < -10:
            market_label = "Below Market Price"
        elif price_diff_percent > 10:
            market_label = "Above Market Price"

        # 3. Demand Label
        analytics, _ = PropertyAnalytics.objects.get_or_create(property=property_obj)
        demand_label = "Steady Interest"
        if analytics.views_count > 100:
            demand_label = "High Demand Area"
        elif analytics.views_count > 50:
            demand_label = "Hot Listing"

        # 4. Value Score (Simplified)
        value_score = 70 # Base score
        if market_label == "Below Market Price":
            value_score += 20
        if demand_label == "High Demand Area":
            value_score += 5
        if property_obj.negotiable:
            value_score += 5

        return Response({
            "property_id": property_id,
            "average_price_in_city": round(float(avg_price), 2),
            "price_diff_percent": round(float(price_diff_percent), 2),
            "market_status": market_label,
            "demand_status": demand_label,
            "value_score": min(value_score, 100),
            "currency": property_obj.currency
        }, status=status.HTTP_200_OK)
