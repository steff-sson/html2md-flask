"""
Smoke-Tests

1. HTTP: alle Seiten rendern mit 200 und binden das weitzelnet-ui Theme ein.
   Läuft immer (braucht `make theme`, damit theme/weitzelnet/ existiert).

2. Browser (optional): Konsole fehlerfrei, Theme-CSS von ui.weitzelnet.com geladen,
   Icons gerendert, kein horizontales Scrollen bei 1440 und 390 px.
   Aktivieren mit SMOKE_BROWSER=1 gegen einen laufenden Server:

     SMOKE_BROWSER=1 SMOKE_URL=http://127.0.0.1:5104 \
     SMOKE_SHOT_DIR=/pfad/zu/screenshots SMOKE_CHROMIUM=/usr/bin/chromium \
     THEME_BASE=https://ui.weitzelnet.com/v1 \
     .venv/bin/pytest tests/test_smoke.py -k browser

THEME_BASE überschreibt die Theme-Basis (Default ui.weitzelnet.com/v1), z.B. lokal ausgelieferter dist-Stand in CI.
"""

import os
from pathlib import Path

import pytest

from app import create_app

PAGES = ["/"]
THEME_CSS_URL = os.environ.get("THEME_BASE", "https://ui.weitzelnet.com/v1").rstrip("/") + "/weitzelnet.css"


@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as c:
        yield c


@pytest.mark.parametrize("path", PAGES)
def test_page_renders_with_theme(client, path):
    r = client.get(path)
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "weitzelnet.css" in html
    assert "lucide.min.js" in html
    assert "automation-themes" not in html


BROWSER = os.environ.get("SMOKE_BROWSER") == "1"
URL = os.environ.get("SMOKE_URL", "http://127.0.0.1:5104").rstrip("/")
SHOT_DIR = Path(os.environ.get("SMOKE_SHOT_DIR", "smoke-screenshots"))
CHROMIUM = os.environ.get("SMOKE_CHROMIUM") or None


@pytest.mark.skipif(not BROWSER, reason="SMOKE_BROWSER=1 und laufender Server nötig")
@pytest.mark.parametrize("width,name", [(1440, "desktop"), (390, "mobile")])
@pytest.mark.parametrize("path", PAGES)
def test_browser(width, name, path):
    from playwright.sync_api import sync_playwright

    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    console_errors = []
    theme_responses = []

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM)
        page = browser.new_page(viewport={"width": width, "height": 900})
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: console_errors.append(str(e)))
        page.on(
            "response",
            lambda r: theme_responses.append((r.url, r.status)) if THEME_CSS_URL in r.url else None,
        )

        page.goto(URL + path, wait_until="networkidle")

        # Theme-CSS geladen: Token aus tokens.css ist gesetzt
        bg = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--color-background').trim()")
        assert bg.upper() == "#F4F1DE", f"Theme-Token fehlt (Stylesheet nicht geladen?): {bg!r}"
        assert any(status == 200 for _, status in theme_responses), f"Theme-CSS nicht 200: {theme_responses}"

        # Icons: Lucide hat alle data-lucide-Platzhalter ersetzt
        pending_icons = page.evaluate("document.querySelectorAll('i[data-lucide]').length")
        assert pending_icons == 0, f"{pending_icons} Icons nicht gerendert"

        # Kein horizontales Scrollen
        overflow = page.evaluate(
            "document.documentElement.scrollWidth - document.documentElement.clientWidth"
        )
        assert overflow <= 0, f"horizontales Scrollen um {overflow}px bei {width}px Breite"

        page.screenshot(path=str(SHOT_DIR / f"{Path(path).name or 'index'}-{name}.png"), full_page=True)
        browser.close()

    assert not console_errors, f"Konsolenfehler: {console_errors}"
