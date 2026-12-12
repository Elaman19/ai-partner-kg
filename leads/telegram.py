"""Уведомление о новой заявке в Telegram.

Если Telegram не настроен или недоступен, заявка всё равно уже сохранена в базе —
функция просто вернёт False и запишет предупреждение в лог.
"""

import logging

import httpx
from django.conf import settings

logger = logging.getLogger(__name__)

SOURCE_LABELS = {"form": "Форма", "audit": "AI-аудит", "demo": "Демо-чат"}


def format_lead(lead):
    lines = [
        f"🆕 Новая заявка ({SOURCE_LABELS.get(lead.source, lead.source)})",
        f"Имя: {lead.name}",
        f"Телефон: {lead.phone}",
    ]
    if lead.business:
        lines.append(f"Компания: {lead.business}")
    if lead.niche:
        lines.append(f"Ниша: {lead.niche}")
    if lead.message:
        lines.append(f"Сообщение: {lead.message}")
    if lead.audit_answers and lead.audit_answers.get("result"):
        r = lead.audit_answers["result"]
        lines.append(
            f"Аудит: потенциал {r.get('score')}%, теряет ~{r.get('lost_leads_month')} заявок/мес, "
            f"переписка ~{r.get('hours_week')} ч/нед"
        )
    lines.append(f"Язык: {lead.language}")
    return "\n".join(lines)


def notify_new_lead(lead):
    token = settings.TELEGRAM_BOT_TOKEN
    chat_id = settings.TELEGRAM_CHAT_ID
    if not token or not chat_id:
        logger.info("Telegram не настроен, уведомление о заявке %s пропущено", lead.pk)
        return False
    try:
        response = httpx.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": format_lead(lead)},
            timeout=5.0,
        )
        response.raise_for_status()
        return True
    except httpx.HTTPError as exc:
        logger.warning("Не удалось отправить заявку %s в Telegram: %s", lead.pk, exc.__class__.__name__)
        return False
