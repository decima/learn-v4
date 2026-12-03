---
title: "TP - PostgreSQL"
type: "2_exercise"
level: 1
weight: 1
slides: false
---

## Source de données

Un projet Git a été mis à votre disposition pour répondre aux différentes questions, mais n'est absolument pas
nécessaire pour ce TP : <https://github.com/school-of-decima/tp-pgsql-js-skeleton>

- **Serveur distant** : `h91.co:5432` — Interface Adminer : <https://pg.h91.co>
- **Chaîne de connexion distante** : `PG_URL=postgresql://students:*********@h91.co:5432/NOM_DE_LA_BDD`

{{< callout type="note" >}}
**En local (stack Docker `tp-infra`)** :
- Serveur PostgreSQL : `localhost:5432` (`PG_URL=postgresql://students:<PG_STUDENT_PASSWORD>@localhost:5432/NOM_DE_LA_BDD`)
- Interface Adminer : `http://localhost:8081` (serveur `postgres`, utilisateur `students` ou `postgres`)
{{< /callout >}}

---

{{< callout type="caution" >}}
Pour chaque question, il est demandé de fournir la commande SQL utilisée pour répondre à la question.
{{< /callout >}}

{{< callout type="tip" >}}
**Sans installation** : ouvrez `01_tp_postgresql.ipynb` dans votre dossier du [playground](https://playground.h91.co) et écrivez directement votre SQL. La base se choisit avec `\c imdb` et reste active pour les cellules suivantes.
{{< /callout >}}

## Exercice 1 - Création de la base de données

{{< callout type="tip" >}}
Connectez-vous d'abord sur la base système `postgres` (dans Adminer ou `psql`) avant d'exécuter `CREATE DATABASE etuN;`, puis reconnectez-vous sur `etuN` pour créer la table.
{{< /callout >}}

1. Créez une base de données PostgreSQL nommée `etuN` (remplacez `N` par le numéro communiqué en cours, ex. `etu3`).
2. Créez une table `students` avec les colonnes suivantes :
    - `id` : entier, clé primaire, auto-incrémentée (`SERIAL PRIMARY KEY`)
    - `name` : texte, non nul
    - `age` : entier
    - `email` : texte, unique
3. Insérez les données suivantes dans la table `students` :
    - Alice, 23 ans, alice@example.com
    - Bob, 30 ans, bob@example.com
    - Henri, 33 ans, henri@example.com
4. Affichez toutes les données de la table `students`.
5. Mettez à jour l'âge de Bob à 31 ans.
6. Supprimez l'étudiant Alice de la table.
7. Ajoutez une colonne `gender` (texte) à la table `students`.
8. Affichez les données de la table `students` triées par âge décroissant.
9. Comptez le nombre d'étudiants dans la table `students`.
10. Trouvez l'étudiant avec l'âge maximum.
11. Trouvez les étudiants dont le nom commence par `'H'`.
12. Supprimez la colonne `email` de la table `students`.
13. Supprimez la table `students`.
14. Supprimez la base de données `etuN`.

---

## Exercice 2 - Agence de voyages galactique

La base de données à utiliser s’appelle `space_travel`.

{{< callout type="warning" >}}
**Deux pièges réels dans `space_travel` :**
- En PostgreSQL, `ORDER BY rotation_period DESC` place les valeurs `NULL` **en premier** par défaut → utilisez `ORDER BY rotation_period DESC NULLS LAST` (ou `WHERE rotation_period IS NOT NULL`).
- La colonne `birth_year` est stockée au format **texte** (`'72BBY'`, `'41.9BBY'`), où *BBY* signifie *Before the Battle of Yavin* (plus le nombre est grand, plus la naissance est ancienne !).
{{< /callout >}}

1. Lister toutes les planètes.
2. Combien y a-t-il de planètes en base ?
3. Je recherche pour une destination touristique : une planète composée d'au minimum 70% d'eau « liquide ».
4. Je recherche pour une destination touristique : une planète où le jour dure le plus longtemps.
5. Je recherche la planète d'où est originaire `Anakin Skywalker`.
6. Quelle est la répartition du nombre de personnes par couleur d'yeux ?
7. En vous basant sur cette répartition, de quelles planètes sont originaires les gens aux yeux bleus ?
8. Combien y a-t-il de combinaisons possibles de CHEVEUX / PEAU / YEUX de couleurs différentes ?
9. À quel âge Shmi Skywalker a-t-elle eu son fils ?

## Exercice 3 - IMDB

Utilisez la base de données `imdb` fournie pour répondre aux questions suivantes :

1. Faire un schéma de la structure de la base de données.
2. Combien y a-t-il de films dans la base ?
3. Combien y a-t-il de personnes décédées dans la base ?
4. Combien de personnes sont décédées entre 2020 et 2021 ?
5. Combien de personnes ont plus de 100 ans ?
6. Quel âge a la personne la plus âgée ?
7. Trouver toutes les personnes qui ont comme prénom `Henri`.
8. Combien y a-t-il de personnes qui ont un nom de famille qui est `Larget` ?
9. Combien y a-t-il de films par genre ?
10. Quelle est la personne la plus âgée encore vivante à ce jour ?
11. Combien y a-t-il d'acteurs et actrices en base (personnes ayant déjà eu un rôle d'acteur/actrice dans un film) ? *(Indice : dans `principals.category`, vérifiez les deux catégories `'actor'` et `'actress'`.)*
12. Dans combien de films `Brad Pitt` a-t-il joué ?
13. Et avec combien de réalisateurs différents a-t-il tourné ?
14. Combien d'acteurs/actrices ont été leurs propres réalisateurs, dans un film sorti **depuis 2020** ?
15. **(Bonus)** Retirez le filtre sur l'année et affichez le plan avec `EXPLAIN` (**sans `ANALYZE`**, qui exécuterait la requête). Pourquoi est-elle beaucoup plus lente ?
