"""Общий клиент Claude API для демо-чата и AI-плана аудита."""

import anthropic
from django.conf import settings

# Модели, у которых есть серверный fallback при отказе (refusal).
# У Haiku 5.5 его нет — для неё параметр не отправляем.
_FALLBACK_MODELS = {
    "claude-opus-5-5",
    "claude-opus-5",
    "claude-sonnet-5-5",
    "claude-fable-5-2",
    "claude-fable-5-1",
}

_client = None


class AIRefusal(Exception):
    """Модель отказалась отвечать и не выдала ни одного слова."""


def get_client():
    global _client
    if _client is None:
        # Ключ берётся из ANTHROPIC_API_KEY или из профиля `ant auth login`.
        _client = anthropic.AsyncAnthropic(timeout=60.0)
    return _client


async def stream_text(system, messages, *, max_tokens=4096):
    """Асинхронный генератор кусочков ответа Claude.

    Бросает AIRefusal при отказе без текста; ошибки API (anthropic.*Error)
    пробрасываются наверх — их обрабатывает view.
    """
    model = settings.DEMO_MODEL
    extra = {}
    if model in _FALLBACK_MODELS:
        extra = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}

    emitted = False
    async with get_client().beta.messages.stream(
        model=model,
        max_tokens=max_tokens,
        output_config={"effort": "low"},  # чат и короткие планы: low достаточно
        cache_control={"type": "ephemeral"},  # кэшируем неизменный системный промпт
        system=system,
        messages=messages,
        **extra,
    ) as stream:
        async for text in stream.text_stream:
            emitted = True
            yield text
        final = await stream.get_final_message()

    if final.stop_reason == "refusal" and not emitted:
        raise AIRefusal()
