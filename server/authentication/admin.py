from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserProfile

class UserAdmin(BaseUserAdmin):
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'DOB', 'Town')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )

    # Adding list display to show additional fields in the admin list view
    list_display = ('username', 'email', 'first_name', 'last_name', 'DOB', 'Town', 'is_staff')

# Register the User model with the custom UserAdmin
admin.site.register(User, UserAdmin)

# Register UserProfile model
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'profile_picture')  # Display user and profile picture
    search_fields = ('user__username',)  # Search by username

