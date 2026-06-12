from rest_framework import serializers
from .models import (
    Property, PropertyFeature, PropertyImage, PropertyVideo, PropertyLocation, 
    PropertySpecification, PropertyAnalytics, Favorite
)

class PropertyFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyFeature
        fields = ['id', 'name', 'icon']

class PropertyImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyImage
        fields = ['id', 'image_url', 'is_main']

class PropertyVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyVideo
        fields = ['id', 'video_url']

class PropertyLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyLocation
        fields = ['country', 'city', 'area', 'full_address', 'latitude', 'longitude', 'nearby_landmarks']
        extra_kwargs = {
            'city': {'error_messages': {'required': 'City is required', 'blank': 'City is required'}},
            'area': {'error_messages': {'required': 'Area/Locality is required', 'blank': 'Area/Locality is required'}},
            'full_address': {'error_messages': {'required': 'Full address is required', 'blank': 'Full address is required'}},
        }

class PropertySpecificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertySpecification
        fields = ['bedrooms', 'bathrooms', 'kitchens', 'total_floors', 'property_floor', 'area_size', 'year_built', 'furnishing']
        extra_kwargs = {
            'area_size': {'error_messages': {'required': 'Property area size is required'}},
        }

class PropertyAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyAnalytics
        fields = ['views_count', 'saves_count', 'contact_clicks', 'trust_score', 'is_verified_listing']

class PropertySerializer(serializers.ModelSerializer):
    location = PropertyLocationSerializer(read_only=True)
    specification = PropertySpecificationSerializer(read_only=True)
    analytics = PropertyAnalyticsSerializer(read_only=True)
    features = PropertyFeatureSerializer(many=True, read_only=True)
    images = PropertyImageSerializer(many=True, read_only=True)
    videos = PropertyVideoSerializer(many=True, read_only=True)
    owner_name = serializers.ReadOnlyField(source='owner.full_name')
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = Property
        fields = [
            'id', 'title', 'description', 'property_type', 'listing_type', 'price', 
            'currency', 'negotiable', 'status', 'location', 'specification', 
            'analytics', 'features', 'images', 'videos', 'tour_link_360', 
            'contact_number', 'agency_name', 'available_from', 'owner', 'owner_name', 
            'is_favorited', 'created_at'
        ]

    def get_is_favorited(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated:
            return Favorite.objects.filter(user=user, property=obj).exists()
        return False

class PropertyCreateUpdateSerializer(serializers.ModelSerializer):
    location = PropertyLocationSerializer()
    specification = PropertySpecificationSerializer()
    feature_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=PropertyFeature.objects.all(), source='features', write_only=True, required=False
    )

    class Meta:
        model = Property
        fields = [
            'id', 'title', 'description', 'property_type', 'listing_type', 'price', 
            'currency', 'negotiable', 'status', 'location', 'specification', 
            'feature_ids', 'tour_link_360', 'contact_number', 'agency_name', 'available_from'
        ]
        extra_kwargs = {
            'title': {'error_messages': {'required': 'Property title is required', 'blank': 'Property title is required'}},
            'description': {'error_messages': {'required': 'Description is required', 'blank': 'Description is required'}},
            'price': {'error_messages': {'required': 'Price is required'}},
            'property_type': {'error_messages': {'required': 'Property type is required'}},
            'listing_type': {'error_messages': {'required': 'Listing type is required'}},
            'contact_number': {'error_messages': {'required': 'Contact number is required', 'blank': 'Contact number is required'}},
        }

    def create(self, validated_data):
        location_data = validated_data.pop('location')
        specification_data = validated_data.pop('specification')
        features = validated_data.pop('features', [])
        
        property_obj = Property.objects.create(**validated_data)
        
        PropertyLocation.objects.create(property=property_obj, **location_data)
        PropertySpecification.objects.create(property=property_obj, **specification_data)
        PropertyAnalytics.objects.create(property=property_obj)
        
        property_obj.features.set(features)
        return property_obj

    def update(self, instance, validated_data):
        location_data = validated_data.pop('location', None)
        specification_data = validated_data.pop('specification', None)
        features = validated_data.pop('features', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if location_data:
            location = instance.location
            for attr, value in location_data.items():
                setattr(location, attr, value)
            location.save()

        if specification_data:
            specification = instance.specification
            for attr, value in specification_data.items():
                setattr(specification, attr, value)
            specification.save()

        if features is not None:
            instance.features.set(features)

        return instance
