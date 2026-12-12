"""Превращает поток Claude в StreamingHttpResponse с понятными ошибками для посетителя."""

import logging

import anthropic
from django.http import StreamingHttpResponse

from .ai import AIRefusal, stream_text
from .i18n import ui

logger = logging.getLogger(__name__)

# Маркер ошибки в текстовом потоке: JS показывает остаток строки как сообщение об ошибке.
ERROR_MARKER = "[[error]]"


def ai_stream_response(system, messages, *, lang, on_complete=None, max_tokens=4096):
    async def generate():
        parts = []
        try:
            async for chunk in stream_text(system, messages, max_tokens=max_tokens):
                parts.append(chunk)
                yield chunk
        except AIRefusal:
            yield ERROR_MARKER + ui("chat.error", lang)
            return
        except anthropic.RateLimitError:
            logger.warning("Claude API: rate limit")
            yield ERROR_MARKER + ui("chat.error", lang)
            return
        except anthropic.APIStatusError as exc:
            logger.error("Claude API error %s (request id %s)", exc.status_code, exc.request_id)
            yield ERROR_MARKER + ui("chat.error", lang)
            return
        except anthropic.APIConnectionError:
            logger.error("Claude API: connection error")
            yield ERROR_MARKER + ui("chat.error", lang)
            return
        except Exception:  # например, не настроены ключ или профиль Claude API
            logger.exception("Claude API: unexpected error")
            yield ERROR_MARKER + ui("chat.error", lang)
            return

        if on_complete is not None:
            try:
                await on_complete("".join(parts))
            except Exception:
                logger.exception("Не удалось сохранить результат AI-ответа")

    response = StreamingHttpResponse(generate(), content_type="text/plain; charset=utf-8")
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"  # чтобы nginx не буферизовал поток
    return response
