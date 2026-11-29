.PHONY: help build fast preview syllabi polycopies check clean docker-build docker-preview docker-serve tp-up tp-seed tp-down

help: ## Affiche l'aide des commandes disponibles
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

syllabi: ## Régénère les déroulés Qualiopi CCI (HTML + PDF A4 Paysage)
	python3 scripts/generate_syllabi.py
	quarto render formations/CCI/2/data-structures.qmd
	quarto render formations/CCI/2/databases.qmd

polycopies: ## Régénère les polycopiés PDF complets (Structures de données & BDD)
	python3 scripts/generate_polycopies.py
	quarto render courses/fr-data-struct/polycopie-structures-de-donnees.qmd
	quarto render courses/fr-databases/polycopie-bases-de-donnees.qmd

build: ## Build complet local (syllabus + polycopiés + quarto render)
	python3 scripts/generate_syllabi.py
	python3 scripts/generate_polycopies.py
	quarto render

fast: ## Recompile un seul fichier rapidement (ex: make fast FILE=courses/fr-databases/redis.qmd)
	@test -n "$(FILE)" || (echo "Usage: make fast FILE=chemin/vers/fichier.qmd" && exit 1)
	quarto render $(FILE)

preview: ## Lance l'aperçu local avec rechargement à chaud
	quarto preview

check: ## Audit qualité (balises Hugo, images, fuites vie privée, scripts tp-infra)
	python3 scripts/audit_site.py

clean: ## Nettoie les dossiers de build (_site, .quarto)
	rm -rf _site .quarto

docker-build: ## Build complet reproductible via Docker (sans installer Quarto)
	docker compose run --rm build

docker-preview: ## Aperçu live-reload via Docker (http://localhost:4200)
	docker compose up preview

docker-serve: ## Sert _site/ via Nginx Docker (http://localhost:8080)
	docker compose up web

tp-up: ## Démarre la stack Docker 5-BDD (tp-infra)
	cd tp-infra && docker compose up -d

tp-seed: ## Peuple tous les datasets tp-infra (idempotent)
	python3 -u tp-infra/seeds/seed_all.py

tp-down: ## Arrête la stack tp-infra
	cd tp-infra && docker compose down
