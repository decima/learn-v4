# learn-v4 (`v4.h91.co`) — Plateforme de cours centralisée Quarto + Typst

Plateforme centralisée des cours d'Henri Larget, organisée **par discipline** et **par formation** (avec déroulés pédagogiques Qualiopi imprimables).

Une seule source Markdown (`.qmd`) génère :
- **Site web HTML** : thème custom clair/sombre, recherche instantanée, bouton « Copier », navigation par discipline & par formation.
- **PDF éditoriaux via Typst** : fiches de cours, TPs, évaluations, **polycopiés complets auto-générés** et **déroulés pédagogiques Qualiopi A4 paysage**.
- **Slides Reveal.js** : présentations projetables directement depuis les fichiers de cours.

---

## Build rapide (Local ou Docker)

Un `Makefile`, un `Dockerfile` multi-stage et un `docker-compose.yml` sont fournis pour travailler avec ou sans Quarto installé localement :

```bash
# Afficher toutes les commandes disponibles
make help

# --- Workflow local (si Quarto est installé) ---
make build                                          # Génère syllabus + polycopiés + quarto render
make fast FILE=courses/fr-databases/redis.qmd       # Recompile 1 seul fichier (~1-2s)
make preview                                        # Aperçu live-reload
make syllabi                                        # Régénère uniquement les déroulés Qualiopi CCI
make polycopies                                     # Régénère uniquement les 2 polycopiés PDF
make check                                          # Audit qualité (balises, images, vie privée, tp-infra)

# --- Workflow Docker (zéro prérequis local) ---
make docker-build                                   # Build complet dans _site/
make docker-preview                                 # Preview live sur http://localhost:4200
make docker-serve                                   # Sert _site/ via Nginx sur http://localhost:8080

# --- Infrastructure Docker des TPs BDD (5 SGBD + Embedder + Search Lab + Redis Arena) ---
make tp-up                                          # Démarre les 5 BDD + outils
make tp-seed                                        # Peuple tous les datasets (idempotent)
make tp-down                                        # Arrête la stack
```

---

## Structure du projet

```text
learn-v4/
├── _quarto.yml                 # Config globale (navbar, sidebars, formats HTML/Typst/RevealJS)
├── _typst/
│   ├── style.typ               # Style PDF éditorial (code blocks & tableaux propres)
│   ├── syllabus-landscape.typ  # Template A4 paysage Qualiopi (sans page blanche)
│   └── fix-tables.lua          # Filtre Lua Pandoc pour colonnes auto-ajustées en Typst
├── styles.scss / slides.scss   # Thème custom Quarto & Reveal.js (Space Grotesk + Plus Jakarta + JetBrains Mono)
├── scripts/
│   ├── generate_syllabi.py     # Génère les déroulés CCI HTML + PDF depuis YAML
│   ├── generate_polycopies.py  # Génère les polycopiés complets sans drift
│   └── audit_site.py           # Audit automatisé (balises, images, vie privée, tp-infra)
├── courses/                    # Tous les cours centralisés par discipline (+ archives v1/v2)
├── formations/                 # Page « Par formation » & déroulés Qualiopi imprimables (YAML -> HTML/PDF)
├── guide/                      # Guides techniques (Welcome, PHP, Node, SSH, Traefik)
├── resources/                  # Datasets des TPs (dont netflix-report.zip 100% synthétique)
├── tp-infra/                   # Stack Docker 5 SGBD + FastEmbed (:8085) + Search Lab + Redis Arena
├── Dockerfile                  # Build multi-stage Quarto -> Nginx Alpine
├── docker-compose.yml          # Services build / preview / web
├── Makefile                    # Commandes rapides locales & Docker
└── .expose                     # Routage sandbox-router (v4.h91.co -> _site)
```
