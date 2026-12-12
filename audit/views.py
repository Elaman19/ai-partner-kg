from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from core.content import SERVICES, get_service
from core.i18n import current_lang, pick, ui
from core.ratelimit import allow_ai_request
from core.streaming import ai_stream_response
from leads.forms import LeadForm

from .forms import AuditForm
from .questions import QUESTIONS
from .scoring import compute

PLAN_SYSTEM = """Ты — консультант по внедрению AI для малого и среднего бизнеса в Бишкеке (Кыргызстан).
Владелец бизнеса прошёл короткий онлайн-аудит. По его ответам и расчёту напиши короткий персональный план внедрения AI.

Формат:
- Ровно 3 шага, каждый с новой строки, начинается с «1.», «2.», «3.».
- В каждом шаге 2–3 предложения: что внедрить, как это будет работать именно в этом бизнесе (на его каналах и процессах), какой эффект ожидать.
- В конце одна строка: с чего начать на этой неделе.
- Без markdown-разметки, заголовков и жирного шрифта. Общий объём — до 170 слов.

Правила:
- Предлагай только услуги из списка ниже.
- Цифры бери только из расчёта аудита и не обещай рост выручки в процентах.
- Учитывай специфику Бишкека: клиенты пишут в WhatsApp и Instagram, говорят на русском и кыргызском, часто отправляют голосовые сообщения.

Услуги:
{services}"""


def _services_for_prompt():
    return "\n".join(f"- {pick(s['title'], 'ru')}: {pick(s['short'], 'ru')}" for s in SERVICES)


PLAN_SYSTEM_PROMPT = PLAN_SYSTEM.format(services=_services_for_prompt())


def audit_page(request):
    if request.method == "POST":
        form = AuditForm(request.POST)
        if form.is_valid():
            answers = form.cleaned_data
            request.session["audit"] = {"answers": answers, "result": compute(answers)}
            return redirect("audit:result")
    else:
        form = AuditForm()
    return render(request, "audit/audit.html", {"form": form, "questions": _questions_view(form)})


def _questions_view(form):
    """Вопросы с отмеченными вариантами — для ручной вёрстки квиза."""
    data = form.data if form.is_bound else {}
    items = []
    for n, q in enumerate(QUESTIONS, start=1):
        selected = data.getlist(q["key"]) if hasattr(data, "getlist") else []
        items.append(
            {
                "n": n,
                "key": q["key"],
                "multi": q["multi"],
                "label": q["label"],
                "options": [{"value": v, "label": label, "checked": v in selected} for v, label in q["options"]],
                "errors": form.errors.get(q["key"]) if form.is_bound else None,
            }
        )
    return items


def audit_result(request):
    audit = request.session.get("audit")
    if not audit:
        return redirect("audit:page")
    result = audit["result"]
    return render(
        request,
        "audit/result.html",
        {
            "result": result,
            "recommended": [s for s in (get_service(slug) for slug in result["recommended"]) if s],
            "lead_form": LeadForm(initial={"source": "audit", "niche": audit["answers"].get("niche", "")}),
        },
    )


def describe_answers(answers, lang="ru"):
    lines = []
    for q in QUESTIONS:
        value = answers.get(q["key"])
        values = value if isinstance(value, list) else [value]
        labels = [pick(label, lang) for v, label in q["options"] if v in values]
        lines.append(f"{pick(q['label'], lang)}: {', '.join(labels) or '—'}")
    return "\n".join(lines)


def build_plan_message(audit, lang):
    r = audit["result"]
    language_line = "Ответь на русском языке." if lang == "ru" else "Кыргыз тилинде жооп бер."
    return (
        f"Ответы владельца:\n{describe_answers(audit['answers'])}\n\n"
        f"Расчёт аудита:\n"
        f"- обращений в день: ~{r['leads_day']}\n"
        f"- теряется заявок в месяц из-за скорости ответа: ~{r['lost_leads_month']}\n"
        f"- часов в неделю на переписку: ~{r['hours_week']}, AI может освободить ~{r['hours_saved']}\n"
        f"- рекомендованные услуги: {', '.join(pick(get_service(s)['title'], 'ru') for s in r['recommended'])}\n\n"
        f"{language_line}"
    )


@require_POST
async def audit_plan(request):
    lang = current_lang()
    audit = await request.session.aget("audit")
    if not audit:
        return JsonResponse({"error": "no_audit"}, status=400)
    if not await allow_ai_request(request):
        return JsonResponse({"error": "limit", "message": ui("chat.limit", lang)}, status=429)
    messages = [{"role": "user", "content": build_plan_message(audit, lang)}]
    return ai_stream_response(PLAN_SYSTEM_PROMPT, messages, lang=lang)
