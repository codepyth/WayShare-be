from django.contrib import admin

from apps.core.admin import SoftDeleteAdmin
from .models import Dispute, HandoffPhoto, ParcelDetail


@admin.register(ParcelDetail)
class ParcelDetailAdmin(SoftDeleteAdmin):
    list_display        = ("created_at", "booking", "size", "declared_value_pence", "receiver_name", "deleted_at")
    search_fields       = ("booking__reference", "receiver_name")
    list_select_related = ("booking",)
    raw_id_fields       = ("booking",)
    exclude             = ("delivery_pin_hash",)    # never shown or edited by hand


@admin.register(HandoffPhoto)
class HandoffPhotoAdmin(SoftDeleteAdmin):
    list_display        = ("taken_at", "booking", "stage", "taken_by", "deleted_at")
    list_filter         = ("stage",)
    search_fields       = ("booking__reference",)
    list_select_related = ("booking", "taken_by")
    raw_id_fields       = ("booking", "taken_by")


@admin.register(Dispute)
class DisputeAdmin(SoftDeleteAdmin):
    list_display        = ("created_at", "booking", "category", "raised_by", "outcome", "resolved_at", "deleted_at")
    list_filter         = ("category", "outcome")
    search_fields       = ("booking__reference", "raised_by__email")
    list_select_related = ("booking", "raised_by")
    raw_id_fields       = ("booking", "raised_by")
