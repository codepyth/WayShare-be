from django.contrib import admin

from apps.core.admin import SoftDeleteAdmin
from .models import Message


@admin.register(Message)
class MessageAdmin(SoftDeleteAdmin):
    list_display        = ("sent_at", "booking", "sender", "read_at", "deleted_at")
    search_fields       = ("booking__reference", "sender__email")
    list_select_related = ("booking", "sender")
    raw_id_fields       = ("booking", "sender")
