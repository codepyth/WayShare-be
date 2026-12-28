from django.contrib import admin

from apps.core.admin import SoftDeleteAdmin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(SoftDeleteAdmin):
    list_display        = ("created_at", "booking", "stripe_payment_intent", "amount_pence", "commission_pence",
                           "status", "deleted_at")
    list_filter         = ("status",)
    search_fields       = ("booking__reference", "stripe_payment_intent")
    list_select_related = ("booking",)
    raw_id_fields       = ("booking",)
