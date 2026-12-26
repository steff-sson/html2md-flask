"""
Unit-Tests für Routen und Index-Template. Kein echter Abruf: scrape_url_to_markdown wird gemockt.
"""

import pytest

from app import create_app, limiter


@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    limiter_was_enabled = limiter.enabled
    limiter.enabled = False
    try:
        with app.test_client() as c:
            yield c
    finally:
        limiter.enabled = limiter_was_enabled


def test_index_has_app_hooks_and_no_data_favicon(client):
    html = client.get("/").get_data(as_text=True)
    for hook in ('id="urlInput"', 'id="scrapeBtn"', 'id="errorMsg"', 'id="errorText"',
                 'id="previewSection"', 'id="markdownPreview"', 'id="downloadBtn"', 'id="loadingSpinner"'):
        assert hook in html, f"fehlt: {hook}"
    assert 'data:,' not in html  # eigenes Favicon aus static/
    assert 'href="/static/favicon.svg"' in html
    assert 'class="hidden' not in html  # nur wn-hidden


def test_scrape_empty_url_returns_400(client):
    r = client.post("/scrape", json={"url": ""})
    assert r.status_code == 400
    assert r.get_json() == {"error": "Bitte URL eingeben"}


def test_scrape_success_adds_scheme_and_uses_scraper(client, monkeypatch):
    calls = []

    def fake_scrape(url):
        calls.append(url)
        return "# Titel\n", None

    monkeypatch.setattr("app.routes.scrape_url_to_markdown", fake_scrape)
    r = client.post("/scrape", json={"url": "example.com/artikel"})
    assert r.status_code == 200
    assert r.get_json() == {"markdown": "# Titel\n", "url": "https://example.com/artikel"}
    assert calls == ["https://example.com/artikel"]


def test_scrape_error_from_scraper_returns_400(client, monkeypatch):
    monkeypatch.setattr("app.routes.scrape_url_to_markdown", lambda url: (None, "Keine Daten"))
    r = client.post("/scrape", json={"url": "https://example.com"})
    assert r.status_code == 400
    assert r.get_json() == {"error": "Keine Daten"}


def test_download_returns_markdown_attachment(client):
    r = client.post("/download", json={"markdown": "# Hallo", "url": "https://example.com/artikel"})
    assert r.status_code == 200
    assert r.mimetype == "text/markdown"
    assert "examplecom-artikel.md" in r.headers["Content-Disposition"]  # Punkte werden entfernt (bestehendes Verhalten)
    assert r.get_data(as_text=True) == "# Hallo"
