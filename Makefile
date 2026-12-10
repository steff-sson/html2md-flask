.PHONY: install dev theme clean

# weitzelnet-ui Templates (Kontrakt v1) — nur v1/templates/* nach theme/weitzelnet/
THEME_URL := https://github.com/steff-sson/weitzelnet-ui/archive/refs/heads/dist.tar.gz

install: theme
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt

dev: theme
	.venv/bin/python run.py

theme:
	rm -rf theme/weitzelnet
	mkdir -p theme/weitzelnet
	curl -fsSL $(THEME_URL) | tar -xz --wildcards --strip-components=3 -C theme/weitzelnet '*/v1/templates/*'

clean:
	rm -rf .venv __pycache__ theme
