import json
import uuid

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from core.i18n import current_lang, ui
from core.ratelimit import allow_ai_request
from core.streaming import ai_stream_response
from leads.forms import LeadForm

from .models import DemoConversation
from .scenarios import SCENARIOS, get_scenario, system_prompt

MAX_MESSAGES = 20
MAX_CHARS = 1000


def demo_page(request):
    return render(
        request,
        "demo/demo.html",
        {"scenarios": SCENARIOS, "lead_form": LeadForm(initial={"source": "demo"})},
    )


def clean_messages(raw):
    """Проверяет историю диалога. Возвращает список сообщений или None, если она некорректна."""
    if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_MESSAGES:
        return None
    cleaned = []
    for i, msg in enumerate(raw):
        if not isinstance(msg, dict):
            return None
        role = msg.get("role")
        content = msg.get("content")
        expected = "user" if i % 2 == 0 else "assistant"
        if role != expected or not isinstance(content, str):
            return None
        content = content.strip()
        if not content or len(content) > MAX_CHARS:
            return None
        cleaned.append({"role": role, "content": content})
    if cleaned[-1]["role"] != "user":
        return None
    return cleaned


def _parse_uuid(value):
    try:
        return uuid.UUID(str(value))
    except (ValueError, TypeError):
        return None


@require_POST
async def chat(request):
    lang = current_lang()
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "bad_request"}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"error": "bad_request"}, status=400)

    scenario = get_scenario(data.get("scenario"))
    messages = clean_messages(data.get("messages"))
    if scenario is None or messages is None:
        return JsonResponse({"error": "bad_request"}, status=400)

    if not await allow_ai_request(request):
        return JsonResponse({"error": "limit", "message": ui("chat.limit", lang)}, status=429)

    conversation_id = _parse_uuid(data.get("conversation_id"))

    async def save(reply):
        if conversation_id is None or not reply:
            return
        await DemoConversation.objects.aupdate_or_create(
            conversation_id=conversation_id,
            defaults={
                "scenario": scenario["slug"],
                "messages": messages + [{"role": "assistant", "content": reply}],
                "language": lang,
            },
        )

    return ai_stream_response(system_prompt(scenario["slug"]), messages, lang=lang, on_complete=save)
