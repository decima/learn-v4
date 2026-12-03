---
title: "Projet Netflix Viewer"
type: "3_evaluation"
level: 1
weight: 1
slides: false
---

{{< callout type="caution" >}}
Lire attentivement **TOUT** le sujet avant de commencer le projet. Pensez également à consulter les règles sur [le travail en équipe](/about/teamwork/), [l'IA et l'enseignement](/about/ai-and-teaching/) et [les règles pour me contacter](/about/contact/).
{{< /callout >}}

## Modalités générales

- **Durée** : 5 semaines (date de rendu communiquée par l'intervenant).
- **Équipe** : par groupe de **2 à 3 personnes maximum**.
- **Langages libres** : JavaScript/Node.js, Python, Go, PHP… *(aucune POO ni framework complexe n'est attendu : des scripts simples et une API REST sobre suffisent largement).*
- **Zéro ORM (requêtes natives obligatoires)** : utilisez directement les drivers natifs (`pg`/`psycopg`/PDO en SQL paramétré, client Elasticsearch ou HTTP DSL, client Redis) — **pas d'ORM** (Prisma, Sequelize, TypeORM, SQLAlchemy ORM, Doctrine…).
- **Stack imposée (architecture multi-bases)** : **PostgreSQL** + **Elasticsearch** + **Redis**, lancés en local via le **`docker-compose.yml`** fourni ci-dessous.
- **Rendu** : dépôt **GitHub** (invitez `decima` sur le projet) avec un historique Git régulier et représentatif du travail de chacun.

---

## Objectif du projet

L'objectif de ce projet est de mettre en place une **architecture réaliste multi-bases** (*polyglot persistence*) où chaque SGBD est utilisé pour ce qu'il sait faire de mieux, à partir d'un historique de visionnage Netflix réel (~12 500 entrées, 2014–2026) :

1. **PostgreSQL** *(source de vérité, schéma fourni)* : stocke les profils, les films, les séries/saisons/épisodes et les sessions de visionnage → alimente les **statistiques de profil** et les **pages détail (Film, Série, Épisode)**.
2. **Elasticsearch** *(moteur de recherche)* : indexe le catalogue nettoyé → alimente la **page Catalogue** (recherche full-text tolérante aux fautes + filtres à facettes).
3. **Redis** *(cache & temps réel)* : met en **cache** les statistiques de profil (avec TTL et header `X-Cache: HIT / MISS`) et maintient un **classement temps réel** des fiches les plus consultées dans l'application.

---

## Données fournies

Téléchargez le fichier CSV contenant l'historique de visionnage (`ViewingActivity.csv`) :

[Télécharger le jeu de données (`ViewingActivity.csv`)](/resources/db/ViewingActivity.csv)

Il est également possible d'utiliser votre propre export Netflix via [votre compte](https://www.netflix.com/account/getmyinfo) (fichier `CONTENT_INTERACTION/ViewingActivity.csv` de l'archive) *(attention : le temps de traitement Netflix peut prendre plusieurs jours, et **ne committez jamais** vos données personnelles sur GitHub — utilisez `.gitignore`)*.

Le fichier `ViewingActivity.csv` brut contient de vraies imperfections qu'il faudra nettoyer avant insertion :

- des contenus annexes dans `Supplemental Video Type` (`HOOK`, `TRAILER`, `TEASER_TRAILER`, `RECAP`, `PROMOTIONAL`, `CINEMAGRAPH`, `CHARACTER`, etc.),
- des lignes aux **titres vides ou malformés**,
- des visionnages très courts (zapping de quelques secondes) : à vous de définir et justifier un seuil minimal (ex. `< 1 min`),
- des **espaces insécables** (`\u00a0`) dans les titres,
- des titres hétérogènes mêlant **films** (certains contenant `:` dans leur titre, ex. `Altered Carbon: Resleeved`) et **séries** (`Saison`, `Season`, `Mini-série`, `Partie`, `Livre`, `Épisode`).

---

## Étape 1 : Infrastructure Docker & Schéma PostgreSQL (fournis)

### `docker-compose.yml` fourni

Placez ce fichier `docker-compose.yml` et le fichier `init.sql` ci-dessous à la racine de votre projet, puis lancez **`docker compose up -d`** pour démarrer vos 3 bases de données en local :

```yaml
services:
  postgres:
    image: postgres:17-alpine
    container_name: netflix-postgres
    restart: unless-stopped
    environment:
      POSTGRES_USER: netflix
      POSTGRES_PASSWORD: netflix_password
      POSTGRES_DB: netflix
    ports:
      - "5432:5432"
    volumes:
      - pg_data:/var/lib/postgresql/data
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U netflix -d netflix"]
      interval: 5s
      timeout: 5s
      retries: 10

  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.17.4
    container_name: netflix-elasticsearch
    restart: unless-stopped
    environment:
      discovery.type: single-node
      xpack.security.enabled: "false"
      ES_JAVA_OPTS: "-Xms512m -Xmx512m"
    ports:
      - "9200:9200"
    volumes:
      - es_data:/usr/share/elasticsearch/data
    healthcheck:
      test: ["CMD-SHELL", "curl -fsS http://localhost:9200/_cluster/health || exit 1"]
      interval: 10s
      timeout: 5s
      retries: 15

  redis:
    image: redis:7-alpine
    container_name: netflix-redis
    restart: unless-stopped
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 10

volumes:
  pg_data:
  es_data:
  redis_data:
```

> **Connexions locales** :
> - **PostgreSQL** : `postgresql://netflix:netflix_password@localhost:5432/netflix`
> - **Elasticsearch** : `http://localhost:9200`
> - **Redis** : `redis://localhost:6379`
>
> *(Si vous modifiez `init.sql` après un premier lancement, réinitialisez le volume Postgres avec `docker compose down -v && docker compose up -d`.)*

### Schéma PostgreSQL imposé (`init.sql`)

Vous devez respecter la structure suivante pour vos données nettoyées *(vous pouvez ajouter des colonnes ou tables supplémentaires pour les bonus, par exemple pour TMDB, tant que ce socle est respecté)* :

```mermaid
erDiagram
    profiles ||--o{ viewings : "watches"
    contents ||--o{ seasons : "has"
    seasons ||--o{ episodes : "contains"
    contents ||--o{ viewings : "watched_in"
    episodes ||--o{ viewings : "watched_as"

    profiles {
        serial id PK
        text name UK
    }
    contents {
        serial id PK
        text title
        text type "movie | series"
    }
    seasons {
        serial id PK
        int content_id FK
        text label
        int season_number
    }
    episodes {
        serial id PK
        int season_id FK
        text title
        int episode_number
    }
    viewings {
        serial id PK
        int profile_id FK
        int content_id FK
        int episode_id FK "NULL pour un film"
        timestamp start_time
        int duration_sec
        text device
        text country
    }
```

Fichier **`init.sql`** à placer à côté du `docker-compose.yml` :

```sql
CREATE TABLE profiles (
    id   SERIAL PRIMARY KEY,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE contents (
    id    SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    type  TEXT NOT NULL CHECK (type IN ('movie', 'series')),
    UNIQUE (title, type)
);

CREATE TABLE seasons (
    id            SERIAL PRIMARY KEY,
    content_id    INT NOT NULL REFERENCES contents(id) ON DELETE CASCADE,
    label         TEXT NOT NULL,
    season_number INT,
    UNIQUE (content_id, label)
);

CREATE TABLE episodes (
    id             SERIAL PRIMARY KEY,
    season_id      INT NOT NULL REFERENCES seasons(id) ON DELETE CASCADE,
    title          TEXT NOT NULL,
    episode_number INT,
    UNIQUE (season_id, title)
);

CREATE TABLE viewings (
    id           SERIAL PRIMARY KEY,
    profile_id   INT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    content_id   INT NOT NULL REFERENCES contents(id) ON DELETE CASCADE,
    episode_id   INT REFERENCES episodes(id) ON DELETE SET NULL,
    start_time   TIMESTAMP NOT NULL,
    duration_sec INT NOT NULL CHECK (duration_sec >= 0),
    device       TEXT,
    country      TEXT
);

CREATE INDEX idx_seasons_content     ON seasons (content_id);
CREATE INDEX idx_episodes_season     ON episodes (season_id);
CREATE INDEX idx_viewings_profile    ON viewings (profile_id);
CREATE INDEX idx_viewings_content    ON viewings (content_id);
CREATE INDEX idx_viewings_episode    ON viewings (episode_id);
CREATE INDEX idx_viewings_start_time ON viewings (start_time);
```

---

## Étape 2 : Script d'ingestion & nettoyage

Développez un script reproductible (lancé en une commande, documentée dans le `README.md`) qui :

1. Lit `ViewingActivity.csv`.
2. Nettoie et normalise les données (filtrage des `Supplemental Video Type`, titres vides/corrompus, espaces insécables, seuil de durée minimale, conversion de `Duration` en secondes, découpage propre **film** vs **série / saison / épisode** avec extraction de `season_number` et `episode_number` quand présents).
3. Insère les données propres dans **PostgreSQL** en respectant le schéma imposé (`profiles`, `contents`, `seasons`, `episodes`, `viewings` — sans doublons ; pensez aux transactions / insertions groupées pour que l'import reste rapide).
4. Crée un index **Elasticsearch** avec un **mapping explicite** (`text` pour la recherche full-text, `keyword` pour les filtres/facettes, `integer`/`date` pour les années et compteurs) et y indexe le catalogue nettoyé (un document par film ou série, avec son `id` PostgreSQL, son titre, son type, les années de visionnage, les profils l'ayant regardé, le nombre de visionnages / saisons / épisodes, etc.).
5. **Bonus** : enrichir les films et séries via une API externe ([TMDB](https://developer.themoviedb.org/docs/getting-started), [OMDb](https://www.omdbapi.com/), [TheTVDB](https://thetvdb.com/api-information)) pour récupérer affiches, genres, synopsis ou années de sortie officielles.

---

## Étape 3 : API & Application Web de visualisation

Développez une API (routes `GET` simples, lecture seule après ingestion) et une **interface web sobre** permettant d'explorer les données *(le design / CSS n'est pas évalué : privilégiez une interface simple et fonctionnelle)*.

### a) Page « Catalogue » *(alimentée par Elasticsearch)*

Liste les films et séries indexés dans Elasticsearch, avec :

- une **barre de recherche full-text** sur les titres, **tolérante aux fautes de frappe** (`fuzziness`),
- des **filtres à facettes** (avec compteurs calculés par Elasticsearch via `aggs` / `terms`) :
  - type (`movie` / `series`),
  - année de visionnage,
  - profil ayant regardé le contenu,
  - *(Bonus : genre, si enrichi via TMDB/OMDb)*,
- un bloc **« Les plus consultés »** alimenté par **Redis** (voir ci-dessous).

### b) Page « Profil » *(alimentée par PostgreSQL + mise en cache Redis)*

En sélectionnant un profil, afficher :

- le nombre total de films et de séries distincts vus,
- le temps total de visionnage cumulé,
- le **Top 5 des films** les plus regardés (précisez et appliquez une règle claire : durée cumulée ou nombre de sessions après filtrage),
- le **Top 5 des séries** les plus regardées (en nombre d'épisodes vus),
- les **profils aux goûts similaires** (en fonction des contenus vus en commun),
- un **graphique d'activité au fil du temps** (par mois / année, agrégé en SQL via `DATE_TRUNC`),
- *(Bonus : graphique par heure de la journée, répartition des appareils utilisés, ou répartition par genre si enrichi)*.

**Cache Redis obligatoire sur les stats de profil** :
- Le résultat de l'endpoint des statistiques d'un profil doit être mis en cache dans **Redis** avec un **TTL** (ex. 60 à 300 secondes).
- L'API doit renvoyer un en-tête HTTP **`X-Cache: MISS`** lors du calcul depuis PostgreSQL, puis **`X-Cache: HIT`** lorsque la réponse provient de Redis.

### c) Pages « Détail » *(PostgreSQL + compteur Redis)*

{{< columns >}}
{{< column width="50%" >}}
#### Détail d'une Série
- Titre de la série *(Bonus : affiche / synopsis via TMDB ou OMDb)*
- Temps total cumulé et liste des profils ayant regardé cette série
- **Liste des saisons** (nombre d'épisodes vus et durée cumulée par saison), chacune listant ses **épisodes cliquables** (numéro, titre, nombre de vues)
{{< /column >}}

{{< column width="50%" >}}
#### Détail d'un Film
- Titre du film *(Bonus : durée officielle, affiche et année de sortie via TMDB ou OMDb)*
- Nombre total de visionnages et durée cumulée
- Historique des profils ayant regardé ce film (dates, durées, appareils)
{{< /column >}}
{{< /columns >}}

#### Détail d'un Épisode *(en cliquant sur un épisode depuis une saison)*
- **Fil d'Ariane cliquable** : *Série › Saison › Épisode* (ex. `Peaky Blinders › Saison 3 › Épisode 6 — Faux-semblants`)
- Nombre total de visionnages et durée cumulée sur cet épisode
- **Historique complet des visionnages** : profil, date/heure (`start_time`), durée regardée (`duration_sec`) et appareil (`device`)

**Temps réel Redis obligatoire** : chaque consultation d'une fiche film ou série incrémente son score dans un **Sorted Set Redis** (`ZINCRBY`), utilisé pour afficher le **Top des fiches les plus consultées** dans l'application.

### Bonus (au choix)

- **Recherche vectorielle / hybride** dans Elasticsearch (ex. recherche sémantique sur les titres et synopsis si enrichis).
- **Recommandations par graphe avec Neo4j** en complément (*« contenus regardés par les profils similaires que ce profil n'a pas encore vus »*).

---

## Rendu attendu

Un dépôt **GitHub** contenant :

- Le `docker-compose.yml` et le fichier `init.sql` (schéma PostgreSQL).
- Le script d'ingestion/nettoyage, le backend (API) et l'interface web.
- Un fichier **`README.md`** complet comprenant :
  1. La structure du projet et les prérequis.
  2. Les commandes exactes pour tout lancer (`docker compose up -d`, script d'ingestion, lancement de l'application).
  3. Vos **règles de nettoyage et mini-bilan chiffré** sur `ViewingActivity.csv` : nombre exact de lignes brutes, retenues et rejetées (par motif : `Supplemental Video Type`, titre vide, durée inférieure au seuil…), ainsi qu'**au moins 2 exemples réels de titres pièges** rencontrés dans le CSV et la façon dont votre script les a découpés.
  4. Vos **5 à 8 requêtes clés en langage natif** (SQL PostgreSQL, DSL Elasticsearch et commandes Redis) brièvement commentées — afin de montrer que les calculs sont bien faits par les SGBD et non en mémoire dans le code.
  5. Un **retour d'expérience** : ce qui a bien fonctionné, les difficultés rencontrées, ce que vous feriez différemment.

{{< callout type="important" >}}
**Rappel IA & sobriété** : consultez [IA et enseignement](/about/ai-and-teaching/). Vous devez maîtriser chaque ligne rendue. Tout code sur-ingénieré (architecture inutilement complexe, utilisation d'un ORM au lieu de requêtes natives, calculs faits en JS/Python au lieu de la base de données, ou incohérences avec le `README.md`) sera pénalisé.
{{< /callout >}}

---

## Critères d'évaluation (`/20`)

| Catégorie | Points | Critères évalués |
|---|---:|---|
| **Ingestion & nettoyage** | `/4` | Robustesse et pertinence du nettoyage (trailers, titres vides, `\u00a0`, seuil durée, découpage films/séries/saisons/épisodes), respect du schéma PostgreSQL, rapidité et absence de doublons |
| **PostgreSQL (requêtage)** | `/5` | Pertinence et qualité des requêtes SQL (jointures `contents → seasons → episodes → viewings`, agrégations, `DATE_TRUNC`, profils similaires) : les calculs sont faits en base, pas en mémoire applicative |
| **Elasticsearch** | `/4` | Mapping propre (`text` vs `keyword`), recherche full-text tolérante aux fautes (`fuzziness`), facettes et filtres fonctionnels |
| **Redis** | `/3` | Cache fonctionnel avec TTL et header `X-Cache: HIT / MISS`, Sorted Set des fiches les plus consultées opérationnel |
| **Application & reproductibilité** | `/2` | `docker-compose.yml` qui démarre sans erreur, script d'ingestion reproductible, pages attendues (Catalogue, Profil, Film, Série/Saisons, Épisode) fonctionnelles *(design non noté)* |
| **Qualité, README & Git** | `/2` | README clair (lancement, règles de nettoyage, requêtes natives commentées, retour d'expérience), historique Git incrémental, code lisible et sobre |
| **Bonus** | `+` | Enrichissement TMDB/OMDb, recherche vectorielle/hybride, recommandation Neo4j, graphiques supplémentaires |
