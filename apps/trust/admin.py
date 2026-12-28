from django.contrib import admin

from apps.core.admin import SoftDeleteAdmin
from .models import Block, Declaration, Report, Review


@admin.register(Review)
class ReviewAdmin(SoftDeleteAdmin):
    list_display        = ("created_at", "booking", "author", "subject", "rating", "published_at", "deleted_at")
    list_filter         = ("rating",)
    search_fields       = ("booking__reference", "author__email", "subject__email")
    list_select_related = ("booking", "author", "subject")
    raw_id_fields       = ("booking", "author", "subject")


@admin.register(Report)
class ReportAdmin(SoftDeleteAdmin):
    list_display        = ("created_at", "category", "status", "reporter", "subject", "resolved_at", "deleted_at")
    list_filter         = ("status", "category")
    search_fields       = ("reporter__email", "subject__email", "booking__reference")
    list_select_related = ("reporter", "subject")
    raw_id_fields       = ("reporter", "subject", "booking", "resolved_by")


@admin.register(Block)
class BlockAdmin(SoftDeleteAdmin):
    list_display        = ("created_at", "blocker", "blocked", "deleted_at")
    search_fields       = ("blocker__email", "blocked__email")
    list_select_related = ("blocker", "blocked")
    raw_id_fields       = ("blocker", "blocked")


@admin.register(Declaration)
class DeclarationAdmin(SoftDeleteAdmin):
    list_display        = ("accepted_at", "user", "kind", "text_version", "ip", "deleted_at")
    list_filter         = ("kind", "text_version")
    search_fields       = ("user__email",)
    list_select_related = ("user",)
    raw_id_fields       = ("user",)
