"""Расчёт результата AI-аудита по ответам квиза.

Все коэффициенты — грубые оценки для МСБ. Это ориентир для разговора с клиентом,
а не точный прогноз. Подкручивайте их по мере накопления реальных данных.
"""

# Середина диапазона «обращений в день»
LEADS_PER_DAY = {"lt5": 3, "5_20": 12, "20_50": 35, "gt50": 70}

# Доля обращений, которые теряются из-за скорости ответа
LOSS_BY_RESPONSE = {"lt5m": 0.05, "lt1h": 0.12, "hours": 0.25, "next_day": 0.40}
EXTRA_LOSS_NO_AFTER_HOURS = 0.08

MINUTES_PER_LEAD = 6  # переписка с одним клиентом в среднем
AI_SHARE = 0.6  # какую часть переписки обычно забирает AI-ассистент

MAX_RECOMMENDATIONS = 4


def compute(answers):
    leads_day = LEADS_PER_DAY[answers["leads_per_day"]]
    loss = LOSS_BY_RESPONSE[answers["response_time"]]
    if answers["after_hours"] == "no":
        loss += EXTRA_LOSS_NO_AFTER_HOURS

    hours_week = round(leads_day * 7 * MINUTES_PER_LEAD / 60, 1)
    pains = set(answers.get("pains") or [])
    channels = set(answers.get("channels") or [])
    big_team = answers["staff"] in ("two_three", "more")

    score = 20 + min(30, leads_day * 0.6) + loss * 60
    if answers["crm"] in ("none", "excel"):
        score += 8
    score += 4 * len(pains)
    score = int(min(95, round(score)))

    recommended = []

    def add(slug):
        if slug not in recommended:
            recommended.append(slug)

    if leads_day >= 5 or pains & {"lost_leads", "slow_answers", "staff_cost"}:
        add("assistant")
    if "calls_quality" in pains or ("phone" in channels and big_team):
        add("calls")
    if answers["niche"] == "retail" or "content" in pains:
        add("content")
    if "documents" in pains or answers["niche"] == "b2b":
        add("knowledge")
    if "no_analytics" in pains or answers["crm"] in ("crm", "1c"):
        add("reports")
    if big_team:
        add("training")
    if not recommended:
        add("assistant")

    return {
        "score": score,
        "leads_day": leads_day,
        "lost_leads_month": round(leads_day * 30 * loss),
        "hours_week": hours_week,
        "hours_saved": round(hours_week * AI_SHARE, 1),
        "recommended": recommended[:MAX_RECOMMENDATIONS],
    }
