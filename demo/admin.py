from django.contrib import admin
from django.utils.html import format_html_join

from .models import DemoConversation


@admin.register(DemoConversation)
class DemoConversationAdmin(admin.ModelAdmin):
    list_display = ("updated_at", "scenario", "language", "turns", "first_question")
    list_filter = ("scenario", "language", "created_at")
    readonly_fields = ("conversation_id", "scenario", "language", "created_at", "updated_at", "dialog")
    exclude = ("messages",)

    @admin.display(description="Первый вопрос")
    def first_question(self, obj):
        first = next((m["content"] for m in obj.messages if m.get("role") == "user"), "")
        return first[:80]

    @admin.display(description="Диалог")
    def dialog(self, obj):
        return format_html_join(
            "",
            "<p><b>{}:</b> {}</p>",
            (("Клиент" if m.get("role") == "user" else "Бот", m.get("content", "")) for m in obj.messages),
        )
