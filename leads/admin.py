from django.contrib import admin

from .models import Lead


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("created_at", "name", "phone", "business", "niche", "source", "status", "language")
    list_display_links = ("name",)
    list_editable = ("status",)
    list_filter = ("status", "source", "niche", "language", "created_at")
    search_fields = ("name", "phone", "business", "message")
    readonly_fields = ("created_at", "audit_answers", "utm", "language", "source")
    fieldsets = (
        (None, {"fields": ("status", "name", "phone", "business", "niche", "message", "notes")}),
        ("Откуда пришла", {"fields": ("source", "language", "utm", "created_at")}),
        ("Ответы AI-аудита", {"fields": ("audit_answers",), "classes": ("collapse",)}),
    )
