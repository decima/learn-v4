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
