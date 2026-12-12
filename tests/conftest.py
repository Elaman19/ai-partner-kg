import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def _settings(settings):
    settings.ALLOWED_HOSTS = ["testserver", "localhost"]
    settings.TELEGRAM_BOT_TOKEN = ""
    settings.TELEGRAM_CHAT_ID = ""
    settings.AI_LIMIT_PER_IP_HOUR = 30
    settings.AI_DAILY_LIMIT = 500
    cache.clear()
    yield
    cache.clear()


AUDIT_ANSWERS = {
    "niche": "clinic",
    "leads_per_day": "20_50",
    "channels": ["whatsapp", "instagram", "phone"],
    "response_time": "hours",
    "after_hours": "no",
    "crm": "excel",
    "staff": "two_three",
    "pains": ["lost_leads", "calls_quality"],
}
