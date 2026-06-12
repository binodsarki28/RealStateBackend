from django.db import models
from django.conf import settings


class PropertyCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Property Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class PropertySubcategory(models.Model):
    category = models.ForeignKey(PropertyCategory, on_delete=models.CASCADE, related_name='subcategories')
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Property Subcategories'
        unique_together = ('category', 'name')
        ordering = ['category', 'name']

    def __str__(self):
        return f"{self.category.name} > {self.name}"


class PropertyFeature(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.name

class Property(models.Model):
    PROPERTY_TYPE_CHOICES = [('HOUSE', 'House'), ('APARTMENT', 'Apartment'), ('LAND', 'Land'), ('COMMERCIAL', 'Commercial')]
    LISTING_TYPE_CHOICES = [('BUY', 'Buy'), ('RENT', 'Rent')]
    STATUS_CHOICES = [('AVAILABLE', 'Available'), ('SOLD', 'Sold'), ('RENTED', 'Rented')]
    APPROVAL_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    # Core Info
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='properties')
    title = models.CharField(max_length=255)
    description = models.TextField()
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE_CHOICES)
    listing_type = models.CharField(max_length=10, choices=LISTING_TYPE_CHOICES)
    price = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=10, default='NPR')
    negotiable = models.BooleanField(default=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE')
    
    # Admin Management
    is_featured = models.BooleanField(default=False)
    approval_status = models.CharField(max_length=20, choices=APPROVAL_STATUS_CHOICES, default='APPROVED')
    rejection_reason = models.TextField(blank=True, null=True)
    
    # Category
    category = models.ForeignKey(PropertyCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='properties_in_category')
    subcategory = models.ForeignKey(PropertySubcategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='properties_in_subcategory')
    
    # Amenities
    features = models.ManyToManyField(PropertyFeature, related_name='properties')
    
    # Contact
    contact_number = models.CharField(max_length=15, blank=True, null=True)
    agency_name = models.CharField(max_length=255, blank=True, null=True)
    
    # Media
    tour_link_360 = models.URLField(max_length=500, blank=True, null=True)

    # Dates
    available_from = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class PropertyLocation(models.Model):
    property = models.OneToOneField(Property, on_delete=models.CASCADE, related_name='location')
    country = models.CharField(max_length=100, default='Nepal')
    city = models.CharField(max_length=100)
    area = models.CharField(max_length=100)
    full_address = models.TextField()
    latitude = models.DecimalField(max_digits=10, decimal_places=8, blank=True, null=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=8, blank=True, null=True)
    nearby_landmarks = models.TextField(blank=True, null=True)

class PropertySpecification(models.Model):
    FURNISHING_CHOICES = [('FULLY_FURNISHED', 'Fully Furnished'), ('SEMI_FURNISHED', 'Semi Furnished'), ('UNFURNISHED', 'Unfurnished')]
    
    property = models.OneToOneField(Property, on_delete=models.CASCADE, related_name='specification')
    bedrooms = models.IntegerField(default=0)
    bathrooms = models.IntegerField(default=0)
    kitchens = models.IntegerField(default=0)
    total_floors = models.IntegerField(default=1)
    property_floor = models.IntegerField(default=1)
    area_size = models.DecimalField(max_digits=10, decimal_places=2)
    year_built = models.IntegerField(blank=True, null=True)
    furnishing = models.CharField(max_length=20, choices=FURNISHING_CHOICES, default='UNFURNISHED')

class PropertyAnalytics(models.Model):
    property = models.OneToOneField(Property, on_delete=models.CASCADE, related_name='analytics')
    views_count = models.PositiveIntegerField(default=0)
    saves_count = models.PositiveIntegerField(default=0)
    contact_clicks = models.PositiveIntegerField(default=0)
    trust_score = models.IntegerField(default=0)
    is_verified_listing = models.BooleanField(default=False)

class PropertyImage(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='images')
    image_url = models.URLField(max_length=500)
    is_main = models.BooleanField(default=False)

    def __str__(self):
        return f"Image for {self.property.title}"

class PropertyVideo(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='videos')
    video_url = models.URLField(max_length=500)

    def __str__(self):
        return f"Video for {self.property.title}"

class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'property')

class ViewTracking(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='view_logs')
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    viewed_at = models.DateTimeField(auto_now_add=True)
