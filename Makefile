HUGO ?= $(shell command -v hugo 2>/dev/null || echo $(HOME)/.local/bin/hugo)

.PHONY: help build syllabi preview serve check clean docker-build docker-preview docker-serve tp-up tp-seed tp-down

help: ## Affiche l'aide des commandes disponibles
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

syllabi: ## Régénère les déroulés Qualiopi CCI (Markdown Hugo)
	python3 scripts/generate_syllabi.py

build: ## Build complet local (syllabus + hugo --gc --minify)
	@test -d node_modules || npm ci
	python3 scripts/generate_syllabi.py
	$(HUGO) --gc --minify --cleanDestinationDir

preview: ## Lance l'aperçu local avec rechargement à chaud (http://localhost:4200)
	@test -d node_modules || npm ci
	$(HUGO) server --bind 127.0.0.1 --port 4200 --baseURL http://localhost:4200 --appendPort=false --disableFastRender

serve: preview ## Alias de preview

check: ## Audit qualité (liens, images, balises, vie privée, scripts tp-infra)
	python3 scripts/audit_site.py

clean: ## Nettoie les dossiers de build Hugo (public, resources/_gen, hugo_stats.json)
	rm -rf public resources/_gen .hugo_build.lock hugo_stats.json

docker-build: ## Build complet reproductible via Docker (sans installer Hugo/Node)
	docker compose run --rm build

docker-preview: ## Aperçu live-reload via Docker (http://localhost:4200)
	docker compose up preview

docker-serve: ## Sert public/ via Nginx Docker (http://localhost:8080)
	docker compose up web

tp-up: ## Démarre la stack Docker 5-BDD (tp-infra)
	cd tp-infra && docker compose up -d

tp-seed: ## Peuple tous les datasets tp-infra (idempotent)
	python3 -u tp-infra/seeds/seed_all.py

tp-down: ## Arrête la stack tp-infra
	cd tp-infra && docker compose down
