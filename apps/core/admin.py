from django.contrib import admin

from .models import AuditLog, EmailLog


class SoftDeleteAdmin(admin.ModelAdmin):
    # Base for every BaseModel admin: staff see soft-deleted rows too (marked by deleted_at),
    # because the default manager hides them. deleted_at is shown but never typed into a form:
    # filling it in by hand would silently hide the row everywhere else.
    readonly_fields = ("deleted_at",)

    def get_queryset(self, request):
        qs = self.model.all_objects.all()
        ordering = self.get_ordering(request)
        return qs.order_by(*ordering) if ordering else qs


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


@admin.register(EmailLog)
class EmailLogAdmin(SoftDeleteAdmin):
    list_display        = ("created_at", "template", "user", "booking", "status", "sent_at", "deleted_at")
    list_filter         = ("template", "status")
    search_fields       = ("user__email", "booking__reference", "provider_message_id")
    list_select_related = ("user", "booking")
    raw_id_fields       = ("user", "booking")
