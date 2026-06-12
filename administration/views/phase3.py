from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from properties.models import Property, Favorite, ViewTracking
from administration.models import SupportedCountry
from administration.serializers import SupportedCountrySerializer, AIRecommendationSerializer
from properties.serializers import PropertySerializer
from django.db.models import Q, Count
import random

class PublicSupportedCountryListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = SupportedCountrySerializer
    queryset = SupportedCountry.objects.filter(is_active=True).order_by('name')


class AIRecommendationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        
        # 1. Gather user preferences
        fav_properties = Favorite.objects.filter(user=user).values_list('property_id', flat=True)
        viewed_properties = ViewTracking.objects.filter(user=user).values_list('property_id', flat=True).distinct()
        
        user_prop_ids = list(set(list(fav_properties) + list(viewed_properties)))
        
        # If no history, suggest featured properties or most popular ones
        if not user_prop_ids:
            recommendations = Property.objects.filter(
                status='AVAILABLE', 
                approval_status='APPROVED'
            ).order_by('-is_featured', '-analytics__views_count')[:10]
            
            serializer = PropertySerializer(recommendations, many=True, context={'request': request})
            
            # Format with simple match scores
            results = []
            for item in serializer.data:
                results.append({
                    "property_id": item['id'],
                    "title": item['title'],
                    "price": item['price'],
                    "match_score": 85.0 if item.get('is_featured') else 75.0,
                    "match_reasons": ["Highly Rated", "Popular Listing"] if item.get('is_featured') else ["Trending in your region"],
                    "image": item['images'][0]['image_url'] if item.get('images') else None
                })
            return Response(results, status=status.HTTP_200_OK)

        # 2. Build preferences profiles based on user's interactions
        user_props = Property.objects.filter(id__in=user_prop_ids)
        
        preferred_types = user_props.values_list('property_type', flat=True).distinct()
        preferred_cities = user_props.values_list('location__city', flat=True).distinct()
        
        # Find similar properties (excluding what they've already favorited or created)
        similar_properties = Property.objects.filter(
            status='AVAILABLE',
            approval_status='APPROVED'
        ).exclude(
            id__in=user_prop_ids
        ).exclude(
            owner=user
        ).filter(
            Q(property_type__in=preferred_types) |
            Q(location__city__in=preferred_cities)
        ).distinct()[:15]

        results = []
        for prop in similar_properties:
            match_score = 50.0
            reasons = []
            
            if prop.property_type in preferred_types:
                match_score += 20
                reasons.append(f"Matches your interest in {prop.get_property_type_display()}s")
            
            try:
                if prop.location.city in preferred_cities:
                    match_score += 20
                    reasons.append(f"Located in your preferred city: {prop.location.city}")
            except Exception:
                pass

            if prop.is_featured:
                match_score += 10
                reasons.append("Premium Featured Listing")

            # Add some randomness/variety score
            match_score += random.uniform(5, 10)
            
            main_image = prop.images.filter(is_main=True).first()
            image_url = main_image.image_url if main_image else (prop.images.first().image_url if prop.images.exists() else None)

            results.append({
                "property_id": prop.id,
                "title": prop.title,
                "price": float(prop.price),
                "match_score": round(min(match_score, 100.0), 1),
                "match_reasons": reasons if reasons else ["Recommended for you"],
                "image": image_url
            })

        # Sort by match score descending
        results = sorted(results, key=lambda x: x['match_score'], reverse=True)
        return Response(results, status=status.HTTP_200_OK)
