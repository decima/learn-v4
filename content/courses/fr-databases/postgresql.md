---
title: "PostgreSQL"
subtitle: "SGBD relationnel open-source très populaire."
type: "1_course"
level: 1
weight: 1
slides: true
cover: "images/postgresql_cover.jpg"
---

# Bases de données - PostgreSQL

{{< columns >}}
{{< column width="25%" >}}
{{< figure src="images/inline_postgresql_1.svg" alt="Logo PostgreSQL" width="180px" align="center" >}}
{{< /column >}}

{{< column width="75%" >}}
PostgreSQL est un Système de Gestion de Base de Données **Relationnelle** qui utilise le langage SQL.

Ce SGBD est dit ACID :

**Atomicité** - Une transaction est exécutée complètement ou pas du tout si une erreur survient (`COMMIT` ou `ROLLBACK`).

**Cohérence** (*Consistency*) - La base de données respecte toutes ses contraintes d'intégrité (types, clés étrangères, règles) avant et après la transaction.

**Isolation** - Plusieurs transactions concurrentes s'exécutent sans corrompre leurs états intermédiaires respectifs.

**Durabilité** - Une fois la transaction **validée (`COMMIT`)**, ses effets sont persistés sur disque et survivent même si le serveur plante.
{{< /column >}}
{{< /columns >}}

---

## Modélisation relationnelle

Dans une base relationnelle, les données sont organisées en **tables** (lignes = enregistrements, colonnes = attributs typés) reliées par des clés :

- **Clé primaire (`PRIMARY KEY`)** : identifie de façon unique chaque ligne d'une table (ex: `id SERIAL` ou `UUID`).
- **Clé étrangère (`FOREIGN KEY`)** : référence la clé primaire d'une autre table et garantit l'intégrité référentielle.
- **Relations 1-N** : une planète possède plusieurs habitants (`people.planet_id -> planets.id`).
- **Relations N-N** : un acteur joue dans plusieurs films, un film a plusieurs acteurs -> nécessite une **table de jointure** (`movie_actors(movie_id, actor_id)`).

{{< figure src="images/pg_erd.svg" alt="Schéma relationnel PLANETS et PEOPLE" caption="Schéma relationnel PLANETS et PEOPLE" width="85%" align="center" >}}

---

## Mémo DDL & CRUD (Indispensable pour le TP)

{{< columns >}}
{{< column width="50%" >}}
### Structure (DDL)

```sql
CREATE DATABASE etu1;

CREATE TABLE students (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  age INT,
  email TEXT UNIQUE
);

ALTER TABLE students ADD COLUMN gender TEXT;
ALTER TABLE students DROP COLUMN email;
DROP TABLE students;
```
{{< /column >}}

{{< column width="50%" >}}
### Manipulation (CRUD) & Filtres utiles

```sql
INSERT INTO students (name, age, email)
VALUES ('Alice', 23, 'alice@example.com');

UPDATE students SET age = 31 WHERE name = 'Bob';
DELETE FROM students WHERE name = 'Alice';

-- Recherche insensible à la casse (PostgreSQL)
SELECT * FROM students WHERE name ILIKE 'h%';

-- Placer les NULL à la fin lors d'un tri DESC
SELECT name, rotation_period FROM planets
ORDER BY rotation_period DESC NULLS LAST;
```
{{< /column >}}
{{< /columns >}}

---

## Requêtes SQL essentielles

{{< columns >}}
{{< column width="50%" >}}
### Jointures (`JOIN`)

Relier plusieurs tables sur leurs clés :

```sql
SELECT p.name, pl.name AS planet
FROM people p
INNER JOIN planets pl ON pl.id = p.planet_id
WHERE p.eye_color = 'blue';
```

- `INNER JOIN` : uniquement les correspondances des deux côtés.
- `LEFT JOIN` : toutes les lignes de gauche, même sans correspondance à droite (`NULL`).
{{< /column >}}

{{< column width="50%" >}}
### Agrégations (`GROUP BY` / `HAVING`)

Regrouper et calculer des statistiques :

```sql
SELECT eye_color, COUNT(*) AS total
FROM people
GROUP BY eye_color
HAVING COUNT(*) > 5
ORDER BY total DESC;
```

- `WHERE` filtre **avant** le regroupement.
- `HAVING` filtre **après** l'agrégation.
{{< /column >}}
{{< /columns >}}

---

## Indexation & Super-pouvoirs de PostgreSQL

{{< columns >}}
{{< column width="50%" >}}
### Index (B-Tree)

Sans index, PostgreSQL parcourt toute la table (*Sequential Scan*, `O(n)`). Un **index B-Tree** réduit la recherche à `O(log n)`.

```sql
CREATE INDEX idx_people_name ON people(name);
EXPLAIN ANALYZE SELECT * FROM people WHERE name = 'Anakin Skywalker';
```

{{< callout type="tip" >}}
Un index accélère les lectures (`SELECT`), mais ralentit légèrement les écritures (`INSERT`/`UPDATE`) et consomme de l'espace disque.
{{< /callout >}}
{{< /column >}}

{{< column width="50%" >}}
### Au-delà du SQL classique

PostgreSQL supporte nativement des types avancés très utilisés en production :

- **`JSONB`** : stockage JSON binaire indexable (GIN) et requêtable en SQL.
- **`ARRAY`** : colonnes tableaux (`TEXT[]`, `INT[]`).
- **`UUID`**, **`TIMESTAMPTZ`** (dates avec fuseau horaire).
- **Extensions** : `PostGIS` (géospatial), `pgvector` (recherche vectorielle / IA).
{{< /column >}}
{{< /columns >}}

---

# Qui l'utilise ?

- Netflix
- Uber
- Instagram
- Spotify
- Twitch
- Reddit...

---

# Concurrence

- MySQL / MariaDB (subtile différence entre les deux)
- SQLite
- Oracle
- Microsoft SQL Server
- ...[wiki](https://www.wikiwand.com/en/Comparison_of_relational_database_management_systems)
