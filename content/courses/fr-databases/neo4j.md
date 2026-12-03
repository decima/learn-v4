---
title: "Neo4j"
subtitle: "Une base de données orientée graphes."
type: "1_course"
level: 5
weight: 5
slides: true
cover: "images/neo4j_cover.jpg"
---

Neo4j (se lit *NEO FOR J*) (2007) est une base de données **orientée graphe** développée par la société éponyme. Elle est **ACID**
et dispose d'une version open-source "Community" (GPLv3).

{{< callout type="note" >}}
En édition Community standard, Neo4j ne gère qu'une seule base utilisateur (`neo4j`). La distribution open-source **DozerDB** (basée sur Neo4j Community) permet de réactiver le multi-database (`CREATE DATABASE`) en TP.
{{< /callout >}}

Neo4j offre un système de stockage basé sur des **nodes** (nœuds) et des **relationships** (relations orientées) entre ceux-ci. Neo4j
utilise un langage de requête déclaratif nommé **Cypher**.

---

Exemple de requête

```cypher
MATCH (charlie:Person {name: 'Charlie Sheen'})-[:ACTED_IN]->(movie:Movie)
RETURN movie
```

---

## Qui s’en sert?

- Ebay
- Airbus
- Volvo, Toyota,…
- Verizon, Orange, AT&T

---

## Vocabulaire

### Node

Un nœud de données

### Relationship

Lien entre les nœuds

### Properties

Les propriétés peuvent être attachées à des **nœuds** et à des **relations**.

---

# Nœuds & Relations en Cypher

## Opérations CRUD sur les nœuds

{{< columns >}}
{{< column width="50%" >}}
### Créer un nœud

```cypher
CREATE (n:Person:Teacher {firstname: "Henri", lastname: "LARGET"})
```

### Modifier un nœud

```cypher
MATCH (n:Teacher {firstname: "Henri"})
SET n.firstname = "Bob"
RETURN n
```

{{< small-text >}}
(En Neo4j 5+, privilégier `elementId(n)` plutôt que `id(n)` qui est déprécié.)
{{< /small-text >}}
{{< /column >}}

{{< column width="50%" >}}
### Supprimer un nœud

```cypher
// DETACH DELETE supprime aussi les relations attachées
MATCH (n:Person {firstname: "Henri"})
DETACH DELETE n
```

### Récupérer un nœud

```cypher
MATCH (n:Person {firstname: "Henri"})
RETURN n
```
{{< /column >}}
{{< /columns >}}

---

## Relations, `MERGE` & Agrégations

{{< columns >}}
{{< column width="50%" >}}
### Créer une relation (sans doublon avec `MERGE`)

```cypher
MERGE (p:Person {name: "Alice"})
MERGE (g:Gang {name: "Gang des Fraises"})
MERGE (p)-[:MEMBER_OF {since: 2024}]->(g)
```

{{< callout type="tip" >}}
`CREATE` crée systématiquement un nouvel élément (risque de doublons). `MERGE` crée l'élément uniquement s'il n'existe pas déjà.
{{< /callout >}}
{{< /column >}}

{{< column width="50%" >}}
### Agrégations Cypher

```cypher
MATCH (p:Person)-[:MEMBER_OF]->(g:Gang)
RETURN g.name AS gang, count(p) AS members
ORDER BY members DESC
```

Fonctions courantes : `count()`, `sum()`, `avg()`, `min()`, `max()`, `collect()`, `round()`.
{{< /column >}}
{{< /columns >}}

https://neo4j.com/docs/cypher-manual/current/introduction/

---

## Clauses Cypher essentielles (pour le TP)

{{< columns >}}
{{< column width="50%" >}}
### Navigation, filtrage & dédoublonnage

- **Changer de base** (Neo4j Browser / DozerDB) :
  ```cypher
  :use lego
  ```
- **Visualiser le schéma du graphe** :
  ```cypher
  CALL db.schema.visualization()
  ```
- **Filtrer, dédoublonner, trier, limiter** :
  ```cypher
  MATCH (s:Set)-[:IN_THEME]->(t:Theme)
  WHERE t.name = "Police" AND s.year >= 2015
  RETURN DISTINCT s.name, s.year
  ORDER BY s.year DESC
  LIMIT 10
  ```
{{< /column >}}

{{< column width="50%" >}}
### Chaîner des étapes avec `WITH`

`WITH` permet de passer des variables ou des agrégats d'une étape de requête à la suivante (comme un `HAVING` ou un pipeline) :

```cypher
MATCH (s:Set {name: "Medieval Blacksmith"})-[:CONTAINS]->(item:InventoryPart)
      -[:HAS_COLOR]->(c:Color)
WITH c.name AS color, sum(item.quantity) AS total
WHERE total > 100
RETURN color, total
ORDER BY total DESC
```
{{< /column >}}
{{< /columns >}}

---

La force de ce système c’est la relation, on obtient une représentation plus intuitive de la donnée, qui du coup est
plus simple à comprendre et moins lourde pour les requêtes.
