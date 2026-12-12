from django.db import models


class Lead(models.Model):
    class Source(models.TextChoices):
        FORM = "form", "Форма на сайте"
        AUDIT = "audit", "AI-аудит"
        DEMO = "demo", "Демо-чат"

    class Status(models.TextChoices):
        NEW = "new", "Новая"
        IN_PROGRESS = "in_progress", "В работе"
        WON = "won", "Клиент"
        LOST = "lost", "Отказ"

    name = models.CharField("Имя", max_length=100)
    phone = models.CharField("Телефон / WhatsApp", max_length=40)
    business = models.CharField("Компания / сфера", max_length=150, blank=True)
    niche = models.CharField("Ниша", max_length=30, blank=True)
    message = models.TextField("Сообщение", blank=True)
    source = models.CharField("Источник", max_length=10, choices=Source.choices, default=Source.FORM)
    audit_answers = models.JSONField("Ответы аудита", null=True, blank=True)
    language = models.CharField("Язык", max_length=5, default="ru")
    utm = models.JSONField("UTM-метки", null=True, blank=True)
    status = models.CharField("Статус", max_length=15, choices=Status.choices, default=Status.NEW)
    notes = models.TextField("Заметки", blank=True)
    created_at = models.DateTimeField("Создана", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"

    def __str__(self):
        return f"{self.name} ({self.phone})"
