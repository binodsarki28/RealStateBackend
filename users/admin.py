from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'role', 'is_approved', 'is_staff')
    list_filter = ('role', 'is_approved', 'is_staff', 'is_active')
    search_fields = ('email', 'username', 'full_name')
    actions = ['approve_agents']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('full_name', 'role', 'phone_number', 'is_verified', 'is_approved')}),
    )

    @admin.action(description='Approve selected agents')
    def approve_agents(self, request, queryset):
        queryset.update(is_approved=True)

admin.site.register(User, CustomUserAdmin)
