# 🔄 HTML to Markdown

Extrahiere Webseiten-Hauptinhalte als Markdown. Einfach, schnell, selbstgehostet.

## Features

- URL → Markdown-Vorschau → Download
- Nur Hauptinhalt (keine Navigation/Footer)
- Look aus weitzelnet-ui (zentrales Laufzeit-CSS, Templates beim Build geholt)
- Docker-ready mit Multi-Stage Build

## Quick Start

### Lokal

```bash
git clone https://github.com/steff-sson/html2md-flask.git
cd html2md-flask
make install
make dev
```

Öffne: http://localhost:5000

### Docker

```bash
docker compose up -d --build
```

### Nginx Config

**Für SWAG:**
```bash
cp nginx/html2md-swag.conf.example \
   /pfad/zu/swag/nginx/proxy-confs/html2md.subdomain.conf
docker restart swag
```

**Für Standard Nginx**
```
cp nginx/html2md.conf.example /etc/nginx/sites-available/html2md.conf
# Passe server_name und SSL-Pfade an
nginx -t
systemctl reload nginx
```

## Makefile Targets

| Target | Beschreibung |
|--------|-------------|
| `make install` | venv + Theme-Templates + Python-Abhängigkeiten |
| `make dev` | Flask Dev-Server (Port 5000) |
| `make theme` | weitzelnet-ui Templates nach `theme/weitzelnet/` holen (v1) |
| `make clean` | venv, `__pycache__` und `theme/` entfernen |

## Updates

```bash
git pull && docker compose up -d --build
```

## Tech Stack

Flask • Trafilatura • weitzelnet-ui (Laufzeit-CSS) • Docker • GitHub Actions

## Lizenz

MIT
