"""Простой лимит запросов к AI, чтобы демо не съело бюджет.

Два счётчика в Django cache: на IP в час и общий в сутки (все IP вместе).
Для одного процесса хватает LocMemCache; при нескольких воркерах подключите Redis.
"""

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone


def client_ip(request):
    if settings.TRUST_X_FORWARDED_FOR:
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "unknown")


def _keys(request):
    now = timezone.now()
    ip = client_ip(request)
    return (
        f"ai:ip:{ip}:{now:%Y%m%d%H}",
        f"ai:day:{now:%Y%m%d}",
    )


async def allow_ai_request(request):
    """True — можно делать запрос (и он засчитан), False — лимит исчерпан."""
    ip_key, day_key = _keys(request)
    ip_count = await cache.aget(ip_key, 0)
    day_count = await cache.aget(day_key, 0)
    if ip_count >= settings.AI_LIMIT_PER_IP_HOUR or day_count >= settings.AI_DAILY_LIMIT:
        return False
    await cache.aset(ip_key, ip_count + 1, 3600)
    await cache.aset(day_key, day_count + 1, 86400)
    return True
