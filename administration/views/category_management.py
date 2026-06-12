from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsAdmin
from properties.models import PropertyCategory, PropertySubcategory, PropertyFeature
from administration.serializers import (
    PropertyCategorySerializer, PropertySubcategorySerializer, PropertyFeatureAdminSerializer
)

# Categories
class AdminCategoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = PropertyCategorySerializer
    queryset = PropertyCategory.objects.all().order_by('name')

class AdminCategoryDetailUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = PropertyCategorySerializer
    queryset = PropertyCategory.objects.all()
    lookup_field = 'id'

# Subcategories
class AdminSubcategoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = PropertySubcategorySerializer

    def get_queryset(self):
        category_id = self.request.query_params.get('category_id')
        if category_id:
            return PropertySubcategory.objects.filter(category_id=category_id).order_by('name')
        return PropertySubcategory.objects.all().order_by('category__name', 'name')

class AdminSubcategoryDetailUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = PropertySubcategorySerializer
    queryset = PropertySubcategory.objects.all()
    lookup_field = 'id'

# Features / Amenities
class AdminFeatureListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = PropertyFeatureAdminSerializer
    queryset = PropertyFeature.objects.all().order_by('name')

class AdminFeatureDetailUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = PropertyFeatureAdminSerializer
    queryset = PropertyFeature.objects.all()
    lookup_field = 'id'
