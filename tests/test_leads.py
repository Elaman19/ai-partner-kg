from unittest import mock

import httpx
import pytest

from leads.models import Lead
from leads.telegram import format_lead, notify_new_lead

from .conftest import AUDIT_ANSWERS

pytestmark = pytest.mark.django_db

VALID = {
    "name": "Айбек",
    "phone": "+996 700 123 456",
    "business": "Стоматология",
    "niche": "clinic",
    "message": "Хочу бота",
    "consent": "on",
    "source": "form",
    "website": "",
}


def test_lead_is_saved_and_redirects(client):
    response = client.post("/ru/leads/", {**VALID, "utm_source": "instagram"})
    assert response.status_code == 302
    assert response["Location"] == "/ru/leads/thanks/"
    lead = Lead.objects.get()
    assert lead.name == "Айбек"
    assert lead.language == "ru"
    assert lead.utm == {"utm_source": "instagram"}
    assert lead.status == Lead.Status.NEW


def test_lead_language_from_url(client):
    client.post("/ky/leads/", VALID)
    assert Lead.objects.get().language == "ky"


def test_honeypot_blocks_bots(client):
    response = client.post("/ru/leads/", {**VALID, "website": "http://spam"})
    assert response.status_code == 200
    assert Lead.objects.count() == 0


def test_consent_required(client):
    data = dict(VALID)
    del data["consent"]
    client.post("/ru/leads/", data)
    assert Lead.objects.count() == 0


def test_invalid_phone_rejected(client):
    client.post("/ru/leads/", {**VALID, "phone": "abc"})
    assert Lead.objects.count() == 0


def test_audit_lead_gets_answers_from_session(client):
    client.post("/ru/audit/", AUDIT_ANSWERS)
    client.post("/ru/leads/", {**VALID, "source": "audit"})
    lead = Lead.objects.get()
    assert lead.source == "audit"
    assert lead.audit_answers["answers"]["niche"] == "clinic"
    assert "score" in lead.audit_answers["result"]


def test_telegram_skipped_when_not_configured():
    lead = Lead.objects.create(name="A", phone="+996700000000")
    assert notify_new_lead(lead) is False


def test_telegram_sends_message(settings):
    settings.TELEGRAM_BOT_TOKEN = "123:abc"
    settings.TELEGRAM_CHAT_ID = "42"
    lead = Lead.objects.create(name="A", phone="+996700000000", business="Клиника")
    ok_response = httpx.Response(200, request=httpx.Request("POST", "https://api.telegram.org"))
    with mock.patch("leads.telegram.httpx.post", return_value=ok_response) as post:
        assert notify_new_lead(lead) is True
    payload = post.call_args.kwargs["json"]
    assert payload["chat_id"] == "42"
    assert "Клиника" in payload["text"]


def test_telegram_failure_does_not_break_lead(client, settings):
    settings.TELEGRAM_BOT_TOKEN = "123:abc"
    settings.TELEGRAM_CHAT_ID = "42"
    with mock.patch("leads.telegram.httpx.post", side_effect=httpx.ConnectError("down")):
        response = client.post("/ru/leads/", VALID)
    assert response.status_code == 302
    assert Lead.objects.count() == 1


def test_format_lead_includes_audit_summary():
    lead = Lead(name="A", phone="1", source="audit",
                audit_answers={"result": {"score": 70, "lost_leads_month": 300, "hours_week": 24.5}})
    text = format_lead(lead)
    assert "AI-аудит" in text and "70%" in text
