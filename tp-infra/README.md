# Infrastructure Docker des TPs Bases de Données (`tp-infra`)

Stack Docker Compose autonome et reproductible regroupant les **5 SGBD** utilisés dans le module [`fr-databases`](../courses/fr-databases/), leurs **interfaces d'administration web**, les **outils pédagogiques interactifs** (`embedder`, `search-lab`, `redis-arena`) ainsi que des **scripts de seeding idempotents** (Python 3 stdlib, zéro dépendance pip).

## Services inclus

| SGBD / Service | Image / Dossier | Port DB / API | Interface Admin / UI | Port UI | Datasets préchargés |
|---|---|---|---|---|---|
| **PostgreSQL 17** | `postgres:17-alpine` | `5432` | Adminer 4 | `8081` | `space_travel` (SWAPI), `imdb` |
| **Redis 7** | `redis:7-alpine` (32 DBs) | `6379` | Redis Insight / Redis Arena | `5540` | `superheroes.json` (côté étudiant) |
| **MongoDB 8** | `mongo:8` | `27017` | Mongo Express | `8082` | `solarsystem.csv` (côté étudiant) |
| **Elasticsearch 8.17** | `elasticsearch:8.17.4` | `9200` | Kibana Dev Tools | `5601` | `boardgames` (BGG + vecteurs 384d), `dnd5e_fr` (D&D 5e FR + vecteurs), `festivals` (`data.gouv.fr`) |
| **FastEmbed (`embedder/`)** | Build local Python | `8085` | API `/embed` | `8085` | Modèle multilingue 384d (vecteurs pour ES) |
| **Neo4j (DozerDB)** | `graphstack/dozerdb:latest` | `7687` (Bolt) | Neo4j Browser | `7474` | `lego` (Rebrickable) + multi-DB actif |
| **Search Lab (`search-lab/`)** | Python HTTP server | `8090` | Interface web ES + embeddings | `8090` | Playground de requêtes & templates Elasticsearch |
| **Redis Arena (`redis-arena/`)** | Python + Canvas UI | — | Mini-jeu / visualiseur Redis | — | Visualisation temps réel des structures Redis |

## Démarrage rapide

```bash
cd tp-infra
cp .env.example .env
# Éditer .env avec vos mots de passe de promo

docker compose up -d
docker compose ps   # Attendre que tous les services soient healthy
```

## Peuplement des datasets (idempotent)

```bash
python3 -u seeds/seed_all.py
```

Options utiles :
- Un seul ou plusieurs datasets : `python3 -u seeds/seed_all.py --only space_travel,festivals`
- Datasets disponibles : `space_travel`, `imdb`, `boardgames`, `dnd5e_fr`, `festivals`, `lego`, `students` (bases Neo4j personnelles)
- Catalogue LEGO complet : `python3 -u seeds/seed_all.py --only lego --full`

## Outils pédagogiques complémentaires

```bash
# Search Lab (se connecte par défaut à ES :9200 et Embedder :8085)
python3 search-lab/server.py
# -> http://localhost:8090
```

## Playground Jupyter (`go-playground/`)

Kernels Go, PHP, **Redis (Node)**, **MongoDB (Node)**, **PostgreSQL** (SQL direct), **Neo4j** (Cypher direct) et **Elasticsearch** (HTTP direct, avec `"EMBED(texte)"`). La stack `tp-infra` doit être démarrée avant (réseau `tp-infra_tp-bdd`).

```bash
cd go-playground
docker compose --env-file ../.env up -d --build
python3 -m unittest discover -s tp-kernels
```

Les kernels Node écrivent chaque cellule dans `<compte>/<redis|mongodb>/exercices/exN.js`, puis lancent `node index.js exN`. `// exercice:N` sépare les déclarations partagées (au-dessus) du code exécuté (en dessous). `etuN` utilise la base Redis `N` et `etuN_tpmongo` ; le formateur utilise la base Redis `31`.

Les kernels PostgreSQL et Neo4j retiennent la base choisie avec `\c imdb` ou `:use lego`, par défaut celle du compte. `-- exercice:2 base:imdb` ne vaut que pour sa cellule. Affichage limité à 100 lignes, requêtes à 60 s (`QUERY_TIMEOUT`).

## Sécurité avant exposition publique

> [!WARNING]
> Cette stack est conçue pour un **réseau local ou derrière un reverse-proxy authentifié** (ex. Traefik avec BasicAuth) :
> - `mongo-express` a `ME_CONFIG_BASICAUTH: "false"` par défaut (connecté en admin) → **activer BasicAuth ou protéger derrière Traefik** avant toute exposition sur Internet.
> - `elasticsearch` a `xpack.security.enabled: "false"` par défaut pour simplifier les TPs locaux → **ne jamais exposer le port `9200` publiquement** sans proxy/authentification ou rôles en lecture seule.

## Reset complet entre deux promotions

```bash
# 1. Ajuster STUDENT_COUNT dans .env, puis charger la configuration
set -a; . ./.env; set +a

# 2. Bases de données (attendre que tous les services soient healthy avant le seed)
docker compose down -v
docker compose up -d --wait
python3 -u seeds/seed_all.py

# 3. Playground : supprime TOUS les notebooks, y compris ceux du formateur
cd go-playground
docker compose --env-file ../.env down -v
docker compose --env-file ../.env up -d --build
```

Les comptes créés sont `TEACHER_ACCOUNT` (`decima`) et `etu1` à `etuN`. Pour ajouter des étudiants sans reset, augmenter `STUDENT_COUNT`, recharger `.env`, puis lancer `python3 -u seeds/seed_all.py --only students` et `docker compose --env-file ../.env up -d` dans `go-playground/`.
