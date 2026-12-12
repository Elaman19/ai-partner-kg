import pytest

from audit.scoring import compute
from audit.views import build_plan_message

from .conftest import AUDIT_ANSWERS


def test_compute_busy_clinic():
    r = compute(AUDIT_ANSWERS)
    assert r["leads_day"] == 35
    # 35 заявок/день * 30 * (0.25 + 0.08)
    assert r["lost_leads_month"] == round(35 * 30 * 0.33)
    assert r["hours_week"] == 24.5
    assert r["hours_saved"] == 14.7
    assert r["recommended"][0] == "assistant"
    assert "calls" in r["recommended"]
    assert len(r["recommended"]) <= 4
    assert 0 < r["score"] <= 95


def test_compute_small_fast_business_gets_minimal_plan():
    r = compute({
        "niche": "other", "leads_per_day": "lt5", "channels": ["whatsapp"],
        "response_time": "lt5m", "after_hours": "yes", "crm": "crm", "staff": "owner", "pains": [],
    })
    assert r["lost_leads_month"] == round(3 * 30 * 0.05)
    assert r["recommended"] == ["reports"]


def test_compute_retail_gets_content():
    answers = {**AUDIT_ANSWERS, "niche": "retail", "pains": ["content"]}
    assert "content" in compute(answers)["recommended"]


def test_score_capped():
    answers = {**AUDIT_ANSWERS, "leads_per_day": "gt50", "response_time": "next_day",
               "pains": ["lost_leads", "slow_answers", "staff_cost", "calls_quality", "no_analytics", "content", "documents"]}
    assert compute(answers)["score"] == 95


@pytest.mark.django_db
def test_audit_flow(client):
    response = client.post("/ru/audit/", AUDIT_ANSWERS)
    assert response.status_code == 302
    assert response["Location"] == "/ru/audit/result/"
    html = client.get("/ru/audit/result/").content.decode()
    assert "Результат AI-аудита" in html
    assert "/ru/services/assistant/" in html


@pytest.mark.django_db
def test_audit_requires_answers(client):
    response = client.post("/ru/audit/", {"niche": "clinic"})
    assert response.status_code == 200
    assert "has-error" in response.content.decode()


def test_plan_message_language():
    audit = {"answers": AUDIT_ANSWERS, "result": compute(AUDIT_ANSWERS)}
    assert "Кыргыз тилинде" in build_plan_message(audit, "ky")
    msg = build_plan_message(audit, "ru")
    assert "Ответь на русском" in msg
    assert "WhatsApp" in msg  # ответы расписаны словами, а не кодами
