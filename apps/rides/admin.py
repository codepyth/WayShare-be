from django.contrib import admin

from apps.core.admin import SoftDeleteAdmin
from .models import City


@admin.register(City)
class CityAdmin(SoftDeleteAdmin):
    list_display        = ("name", "slug", "is_active", "deleted_at")
    list_filter         = ("is_active",)
    search_fields       = ("name",)
    prepopulated_fields = {"slug": ("name",)}    # typing the name fills in the slug
