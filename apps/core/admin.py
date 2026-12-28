from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    # Read-only: the audit log is append-only, so staff can look but never add, edit or delete.
    list_display        = ("at", "action", "entity", "entity_id", "actor", "ip")
    list_filter         = ("entity", "action")
    search_fields       = ("entity_id", "action", "actor__email")
    list_select_related = ("actor",)
    date_hierarchy      = "at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
