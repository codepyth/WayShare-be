from django.contrib import admin

from apps.core.admin import SoftDeleteAdmin
from .models import City, PickupPoint, RouteDistance


@admin.register(City)
class CityAdmin(SoftDeleteAdmin):
    list_display        = ("name", "slug", "is_active", "deleted_at")
    list_filter         = ("is_active",)
    search_fields       = ("name",)
    prepopulated_fields = {"slug": ("name",)}    # typing the name fills in the slug


@admin.register(PickupPoint)
class PickupPointAdmin(SoftDeleteAdmin):
    list_display        = ("name", "city", "deleted_at")
    list_filter         = ("city",)
    search_fields       = ("name", "city__name")
    list_select_related = ("city",)              # fetch each city in the same query


@admin.register(RouteDistance)
class RouteDistanceAdmin(SoftDeleteAdmin):
    list_display        = ("origin_city", "destination_city", "miles", "deleted_at")
    list_filter         = ("origin_city",)
    list_select_related = ("origin_city", "destination_city")
