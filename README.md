# learn-v4 (`v4.h91.co`) — Plateforme de cours Hugo

Plateforme centralisée des cours d'Henri Larget, organisée **par discipline** et **par formation** (avec déroulés pédagogiques Qualiopi imprimables).

Une seule source Markdown génère :
- **Site web HTML** : thème custom `simple_learn` (Hugo + Tailwind CSS v4 + DaisyUI v5), mode clair/sombre, recherche instantanée, bouton « Copier », navigation par discipline & par formation.
- **Export PDF via `@media print`** : mise en page d'impression HTML optimisée pour les fiches de cours, TPs, évaluations, **polycopiés complets auto-générés** et **déroulés pédagogiques Qualiopi A4 paysage**.
- **Slides Bespoke.js** : présentations projetables directement depuis les pages de cours (`slides: true`).

---

## Build rapide (Local ou Docker)

Un `Makefile`, un `Dockerfile` multi-stage et un `docker-compose.yml` sont fournis pour travailler avec ou sans Hugo/Node installés localement :

```bash
# Afficher toutes les commandes disponibles
make help

# --- Workflow local (Hugo Extended + Node 22 + Python 3 / PyYAML) ---
make build          # Génère syllabi + polycopiés + hugo --gc --minify
make preview        # Aperçu live-reload (http://localhost:4200)
make serve          # Alias de preview
make syllabi        # Régénère uniquement les déroulés Qualiopi CCI
make polycopies     # Régénère uniquement les 2 polycopiés complets
make check          # Audit qualité (liens, images, balises, vie privée, tp-infra)
make clean          # Nettoie public/, resources/_gen/, .hugo_build.lock, hugo_stats.json

# --- Workflow Docker (zéro prérequis local) ---
make docker-build   # Build complet dans public/
make docker-preview # Preview live sur http://localhost:4200
make docker-serve   # Sert public/ via Nginx sur http://localhost:8080

# --- Infrastructure Docker des TPs BDD (5 SGBD + Embedder + Search Lab + Redis Arena) ---
make tp-up          # Démarre les 5 BDD + outils
make tp-seed        # Peuple tous les datasets (idempotent)
make tp-down        # Arrête la stack
```

---

## Structure du projet

```text
learn-v4/
├── hugo.toml                   # Configuration Hugo (mounts, menus, Goldmark, Chroma)
├── package.json                # Dépendances Node (Tailwind CSS v4, DaisyUI v5, Bespoke.js)
├── themes/simple_learn/        # Thème Hugo custom (layouts, shortcodes, CSS/print, JS/Bespoke)
├── content/
│   ├── _index.md               # Page d'accueil
│   ├── license.md              # Licence CC BY 4.0
│   ├── about/                  # Présentation, contact, The Corner, Teamwork
│   ├── guide/                  # Guides techniques (Welcome, PHP, Node, SSH, Traefik)
│   ├── formations/             # Page « Par formation » & déroulés Qualiopi générés
│   └── courses/                # Tous les cours centralisés par discipline (+ archives v1/v2)
├── formations/CCI/2/data/      # Sources YAML des déroulés pédagogiques Qualiopi
├── scripts/
│   ├── generate_syllabi.py     # Génère les déroulés CCI Markdown depuis YAML
│   ├── generate_polycopies.py  # Génère les polycopiés complets sans drift
│   └── audit_site.py           # Audit automatisé (liens, images, balises, vie privée, tp-infra)
├── assets/                     # Assets statiques montés sur /assets/
├── fonts/                      # Polices statiques montées sur /fonts/
├── resources/                  # Datasets des TPs montés sur /resources/ (dont netflix-report.zip)
├── tp-infra/                   # Stack Docker 5 SGBD + FastEmbed (:8085) + Search Lab + Redis Arena
├── Dockerfile                  # Build multi-stage Hugo Extended + Node 22 -> Nginx Alpine
├── docker-compose.yml          # Services build / preview / web
├── Makefile                    # Commandes rapides locales & Docker
└── .expose                     # Routage sandbox-router (v4.h91.co -> 127.0.0.1:4200)
```
