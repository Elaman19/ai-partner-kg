from django.db import models


class DemoConversation(models.Model):
    """Анонимная запись демо-диалога: видно, что спрашивают посетители."""

    conversation_id = models.UUIDField("ID диалога", unique=True)
    scenario = models.CharField("Сценарий", max_length=30)
    messages = models.JSONField("Сообщения", default=list)
    language = models.CharField("Язык сайта", max_length=5, default="ru")
    created_at = models.DateTimeField("Начат", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлён", auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "Демо-диалог"
        verbose_name_plural = "Демо-диалоги"

    def __str__(self):
        return f"{self.scenario} · {self.created_at:%d.%m %H:%M}"

    @property
    def turns(self):
        return sum(1 for m in self.messages if m.get("role") == "user")
