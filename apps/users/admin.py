from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Area, NewUser


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(NewUser)
class CustomUserAdmin(UserAdmin):
    model = NewUser
    list_display = ('username', 'first_name', 'last_name', 'email', 'area', 'is_staff')
    list_filter = ('area', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('Información adicional', {
            'fields': ('birth_date', 'document', 'area'),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Información adicional', {
            'fields': ('birth_date', 'document', 'area'),
        }),
    )
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('username',)
