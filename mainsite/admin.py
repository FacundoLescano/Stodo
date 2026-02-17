from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['email', 'username', 'name', 'lastname', 'is_staff', 'is_active']
    list_filter = ['is_staff', 'is_active']
    search_fields = ['email', 'username', 'name', 'lastname']
    ordering = ['email']

    fieldsets = UserAdmin.fieldsets + (
        ('Información Adicional', {'fields': ('name', 'lastname')}),
    )
