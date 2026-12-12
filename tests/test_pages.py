import pytest

from core.content import NICHES, SERVICES

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("lang", ["ru", "ky"])
def test_main_pages_render(client, lang):
    urls = ["", "demo/", "audit/", "leads/", "leads/thanks/", "privacy/"]
    urls += [f"services/{s['slug']}/" for s in SERVICES]
    urls += [f"for/{n['slug']}/" for n in NICHES]
    for url in urls:
        response = client.get(f"/{lang}/{url}")
        assert response.status_code == 200, url


def test_root_redirects_to_language(client):
    response = client.get("/")
    assert response.status_code == 302
    assert response["Location"].startswith("/ru/")


def test_kyrgyz_page_uses_kyrgyz_texts(client):
    html = client.get("/ky/").content.decode()
    assert 'lang="ky"' in html
    assert "Кызматтар" in html
    html_ru = client.get("/ru/").content.decode()
    assert "Услуги" in html_ru


def test_unknown_service_404(client):
    assert client.get("/ru/services/unknown/").status_code == 404
