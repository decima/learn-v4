---
title: "Adresses & Accès aux bases de données (TP)"
type: "2_exercise"
weight: 0
slides: false
skipOnFullContent: true
---

{{< callout type="note" >}}
Toutes les interfaces web (`*.h91.co`) et les comptes bases de données `students` utilisent le **mot de passe communiqué en cours**.
{{< /callout >}}

## Interfaces Web (HTTPS)

| SGBD / Outil | Interface Web | Usage |
|---|---|---|
| **PostgreSQL** | [pg.h91.co](https://pg.h91.co) | Adminer (serveur `postgres`, utilisateur `students`) |
| **Redis** | [redis.h91.co](https://redis.h91.co) | Redis Insight (32 bases logiques) |
| **MongoDB** | [mongodb.h91.co](https://mongodb.h91.co) | Mongo Express |
| **Elasticsearch** | [es.h91.co](https://es.h91.co) | API HTTP Elasticsearch |
| **Kibana** | [kibana.h91.co](https://kibana.h91.co) | Dev Tools / Console Elasticsearch |
| **Embeddings** | [embeddings.h91.co](https://embeddings.h91.co) | Générateur de vecteurs 384d + doc API (`POST /embed`) |
| **Neo4j (DozerDB)** | [neo4j.h91.co/browser/](https://neo4j.h91.co/browser/) | Neo4j Browser (multi-database actif) |

---

## Détails de connexion par TP

### TP 1 — PostgreSQL
- **Interface Adminer** : <https://pg.h91.co> *(Serveur : `postgres`, Utilisateur : `students`)*
- **Chaîne de connexion** : `postgresql://students:*********@h91.co:5432/NOM_DE_LA_BDD`
- **Bases préchargées (lecture seule)** :
  - `space_travel` (SWAPI — 60 planètes, 82 personnages)
  - `imdb` (dataset IMDb complet)
- **Exercice 1** : connectez-vous d'abord sur la base `postgres` pour exécuter `CREATE DATABASE etuN;`.

### TP 2 — Redis
- **Interface Redis Insight** : <https://redis.h91.co>
- **Chaîne de connexion** : `redis://:*********@h91.co:6379`
- **Bases logiques** : `0` à `31` (`SELECT <n>`, utilisez votre numéro attribué et pas la base `0`).
- **Données** : [superheroes.json](/resources/db/superheroes.json)

### TP 3 — MongoDB
- **Interface Mongo Express** : <https://mongodb.h91.co>
- **Chaîne de connexion** : `mongodb://students:*********@h91.co:27017/?authSource=admin`
  - *(Le paramètre `?authSource=admin` est obligatoire.)*
- **Données** : [solarsystem.csv](/resources/db/solarsystem.csv)

### TP 4 — Elasticsearch & Recherche Vectorielle
- **Console Kibana (Dev Tools)** : <https://kibana.h91.co/app/dev_tools#/console>
- **API Elasticsearch** : <https://es.h91.co>
- **API Embeddings (384d multilingue FR/EN)** : <https://embeddings.h91.co> (`POST /embed`)
- **Index préchargés** :
  - `boardgames` (~21 631 jeux BoardGameGeek + vecteurs 384d)
  - `dnd5e_fr` (2 048 entrées D&D 5e FR + vecteurs 384d)
  - `festivals` (7 283 festivals `data.gouv.fr` avec `geo_point`)

### TP 5 — Neo4j (DozerDB)
- **Interface Neo4j Browser** : <https://neo4j.h91.co/browser/>
- **Connect URL (WSS / TLS)** : `neo4j+s://bolt.h91.co:443` *(ou `bolt+s://bolt.h91.co:443`)*
- **Utilisateur** : `students`
- **Base de données TP (Exercice 2)** : `lego` (`:use lego`)
- **Bases personnelles pré-créées (Exercice 1)** : `etu1` à `etu15` *(votre numéro est communiqué en cours)*
