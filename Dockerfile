# Theme-Stage: weitzelnet-ui Templates (dist-Branch, Kontrakt v1) holen
FROM alpine:3.20 AS theme
RUN apk add --no-cache make curl tar
WORKDIR /build
COPY Makefile ./
RUN make theme

# Runtime stage
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY app/ ./app/
COPY --from=theme /build/theme ./theme/
COPY run.py .
COPY requirements.txt .
RUN python3 -m venv .venv && .venv/bin/pip install --no-cache-dir -r requirements.txt
RUN apt-get purge -y --auto-remove gcc && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser
EXPOSE 5000
CMD [".venv/bin/gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "120", "run:app"]
