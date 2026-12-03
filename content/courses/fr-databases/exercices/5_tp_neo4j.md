---
title: "TP - Neo4j"
type: "2_exercise"
level: 5
weight: 5
slides: false
---

## Ressources

On va utiliser l'instance Neo4j (DozerDB, support multi-database activé) :

- **Interface Neo4j Browser distante** : `https://neo4j.h91.co/browser/`
- **Connexion Bolt distante** :
  ```text
  Neo4j Browser          : neo4j+s://bolt.h91.co:443
  Driver / cypher-shell  : bolt://h91.co:7687
  login: students
  password: *********
  ```

{{< callout type="note" >}}
**En local (stack Docker `tp-infra`)** :
- Interface Neo4j Browser : `http://localhost:7474/browser/`
- Connexion Bolt : `neo4j://localhost:7687` (utilisateur `students` / `<NEO4J_STUDENT_PASSWORD>`, ou `neo4j` / `<NEO4J_ADMIN_PASSWORD>`)
{{< /callout >}}

{{< callout type="tip" >}}
**Sans installation** : ouvrez `05_tp_neo4j.ipynb` dans votre dossier du [playground](https://playground.h91.co) et écrivez directement votre Cypher. La base se choisit avec `:use lego` et reste active pour les cellules suivantes. Gardez Neo4j Browser pour la vue graphe.
{{< /callout >}}

## Exercice 1
En utilisant votre base personnelle, déjà créée (`:use etuN`, où `N` est le numéro communiqué en cours, ex. `:use etu3`) et en utilisant le langage Cypher, créer les
nœuds et relations suivants :

```go
type Person struct {
	Name string
	Born int
}
type Gang struct {
	Name string
}
type MemberOf struct {
	Person Person
	Gang   Gang
	Since  int
}
```

et insérer les étudiants de la promo en tant que personnes dans 3 gangs distincts :

- Gang des Fraises
- Gang des Tomates
- Gang des Concombres

Récupérer les personnes qui font partie du gang des fraises.

## Exercice 2
Pour l’exercice 2, on va utiliser une partie du dataset du catalogue LEGO ([LEGO Catalog Database Downloads](https://rebrickable.com/downloads/)).

{{< callout type="important" >}}
**Avant de commencer** : basculez sur la base `lego` dans Neo4j Browser avec :
```cypher
:use lego
```
Vous pouvez explorer la structure du graphe à tout moment avec `CALL db.schema.visualization()`.
{{< /callout >}}

### Schéma du graphe `lego`

- **Nœuds** : `(:Color {id, name, rgb, is_trans})`, `(:Theme {id, name})`, `(:Set {set_num, name, year, num_parts})`, `(:Part {part_num, name})`, `(:InventoryPart {quantity})`
- **Relations** :
  - `(:Set)-[:IN_THEME]->(:Theme)`
  - `(:Set)-[:CONTAINS {quantity}]->(:InventoryPart)`
  - `(:InventoryPart)-[:OF_PART]->(:Part)`
  - `(:InventoryPart)-[:HAS_COLOR]->(:Color)`

### Questions

1. Lister tous les nœuds `Color`.
2. Trouver le nœud `Color` qui a pour nom : `White`.
3. Trouver le nombre de sets.
4. Lister les noms de tous les `Set` du `Theme` nommé `Police`.
5. Lister toutes les couleurs du set nommé `Medieval Blacksmith` et les trier par ordre alphabétique :

| color |
|---|
| Black |
| Blue |
| Bright Green |
| Bright Light Orange |
| Dark Azure |
| Dark Blue |
| Dark Bluish Gray |
| Dark Brown |
| Dark Orange |
| Dark Red |

6. Lister toutes les couleurs et le nombre de pièces du set nommé `Medieval Blacksmith`, puis trier le résultat par ordre décroissant :

| color | total |
|---|---|
| Reddish Brown | 655 |
| Black | 238 |
| Light Bluish Gray | 237 |
| Dark Bluish Gray | 158 |
| White | 157 |
| … | … |

7. Retrouvez les 2 `set_num` des sets `Elf Boy` et `Elf Girl` :

| BOY | GIRL |
|---|---|
| 10165-1 | 10166-1 |

8. Retrouvez toutes les briques qui sont en commun entre le set `Elf Boy` et `Elf Girl` et donnez leurs noms distincts :

| name |
|---|
| Brick 1 x 2 with Eyes and Smile Print |
| Brick 1 x 2 |
| Plate 2 x 2 |
| Slope Inverted 45° 2 x 1 |
| Slope 45° 2 x 1 with Bottom Pin |
| Slope 45° 2 x 2 |
| Plate Round 1 x 1 with Solid Stud |
| Plate 2 x 4 |

9. Comme à la question d'avant, mais cette fois-ci, avec la même couleur et le même nombre de pièces dans le set (pensez à `DISTINCT` pour éviter les doublons si plusieurs variantes existent) :

| name | quantity | color |
|---|---|---|
| Brick 1 x 2 with Eyes and Smile Print | 1 | Yellow |
| Brick 1 x 2 | 1 | Red |
| Plate 2 x 2 | 1 | Black |
| Brick 1 x 2 | 2 | Blue |
| Plate Round 1 x 1 with Solid Stud | 1 | Yellow |
| Plate Round 1 x 1 with Solid Stud | 2 | Yellow |
| Plate Round 1 x 1 with Solid Stud | 1 | White |
| Plate 2 x 4 | 1 | White |

10. Trouver la quantité totale de pièces de tous les sets confondus de la base.
11. Donner la moyenne arrondie à 2 chiffres après la virgule du nombre de pièces par set.
12. Donner la moyenne arrondie à 2 chiffres après la virgule du nombre de pièces différentes par set.
13. En utilisant les statistiques d'avant, donner la moyenne du nombre de pièces de types différents dans les sets.
14. Vérifier ce calcul en calculant la moyenne des quantités. Les résultats sont-ils identiques ? Quelle valeur utiliseriez-vous ?

## Exercice 3 (bonus)
En reprenant mon arbre généalogique, insérez les données dans votre base graphe.
