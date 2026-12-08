from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "date_of_birth", "is_staff")
    fieldsets = UserAdmin.fieldsets + (
        ("Extra details", {"fields": ("date_of_birth",)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Extra details", {"fields": ("email", "date_of_birth")}),
    )