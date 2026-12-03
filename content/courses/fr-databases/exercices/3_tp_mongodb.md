---
title: "TP - MongoDB"
type: "2_exercise"
level: 3
weight: 3
slides: false
---

## Ressources

Un projet a été mis à disposition pour votre usage afin de réaliser les différents exercices : <https://github.com/school-of-decima/tp-mongodb-js-skeleton>

La bibliothèque MongoDB utilisée est la bibliothèque officielle [mongodb](https://www.mongodb.com/docs/drivers/node/current/).

Je recommande également l'usage de la bibliothèque [csvtojson](https://github.com/Keyang/node-csvtojson) pour lire des CSV et [dayjs](https://day.js.org/) pour la conversion de chaînes en dates.

- **Serveur distant** : `mongodb://students:*********@h91.co:27017/?authSource=admin`
- **Panneau d'admin distant** : <https://mongodb.h91.co>

{{< callout type="note" >}}
**En local (stack Docker `tp-infra`)** :
- URL de connexion : `mongodb://students:<MONGO_STUDENT_PASSWORD>@localhost:27017/?authSource=admin`
- Interface Mongo Express : `http://localhost:8082`
- N'oubliez pas le paramètre `?authSource=admin` dans votre chaîne de connexion, sinon l'authentification échoue !
{{< /callout >}}

---

{{< callout type="tip" >}}
**Sans installation** : ouvrez `03_tp_mongodb.ipynb` dans votre dossier du [playground](https://playground.h91.co). Le client est déjà connecté à votre base.
{{< /callout >}}

**Utiliser une base de données nommée `etuN_tpmongo`** (`N` : numéro communiqué en cours ; MongoDB la crée à la première insertion)

## Exercice 1

[Télécharger `solarsystem.csv`](/resources/db/solarsystem.csv)

En partant du fichier `solarsystem.csv` que vous ajouterez dans le dossier `exercices`, parcourir les différentes données, les convertir au bon format (`parseFloat` pour les nombres, `dayjs` pour les dates et des conversions booléennes) avant de les insérer dans une collection nommée `solarsystem`.

{{< callout type="warning" >}}
**Piège sur les dates dans `solarsystem.csv` :**
Les dates de découverte sont au format européen **`DD/MM/YYYY`** (et 23 lignes ne contiennent qu'une année seule, ex. `2003`). Sans le plugin **`customParseFormat`** de `dayjs`, le jour et le mois sont inversés (format US) ou la date devient invalide !

```js
const dayjs = require('dayjs');
const customParseFormat = require('dayjs/plugin/customParseFormat');
dayjs.extend(customParseFormat);

const d = dayjs(rawDate, ['DD/MM/YYYY', 'YYYY'], true);
```
{{< /callout >}}

## Exercice 2

En partant de la collection `solarsystem`, effectuer les recherches suivantes :

1. Listez toutes les planètes qui font partie du système solaire.
2. Trouver la Terre.
3. Combien de satellites a Saturne ?
4. Compter le nombre de satellites de la Terre.
5. Quel est le rayon de la Terre ?
6. Combien d'astres sont plus grands que la Terre ?
7. Combien d'astres ont été découverts entre le 1er janvier 2000 et le 31 décembre 2004 ?

## Exercice 3

[Télécharger `steamdb-extrait.json`](/resources/db/steamdb-extrait.json) *(4 Mo, 10 000 documents extraits de [leinstay/steamdb](https://github.com/leinstay/steamdb), licence GPL-3.0)*.

Importer les données du fichier dans une collection MongoDB nommée `steam`. Attention, il faut convertir le type du champ `release_date` en date (`Date`) ; 2 757 documents n'ont pas de date (`null`). Il doit y avoir **10 000 documents** dans votre base après import.

## Exercice 4

En utilisant la commande `find` :

1. Combien y a-t-il de documents dans la base ?
2. Combien y a-t-il de documents dont le champ `genres` (ou `tags`) contient `Documentary` ?
3. Lister les noms et Steam App ID (`steam_appid`) des documents de type `kind: "steam"` qui ont un prix (`price_usd`, en centimes) compris entre 100 et 120 dollars (soit `10000` à `12000`).

En utilisant la commande `aggregate` :

1. Combien y a-t-il de documents dans la base ?
2. Combien y a-t-il de documents dont le champ `genres` (ou `tags`) contient `Documentary` ?
3. Lister les noms et Steam App ID (`steam_appid`) des documents de type `kind: "steam"` qui ont un prix (`price_usd`, en centimes) compris entre 100 et 120 dollars (soit `10000` à `12000`).
4. Lister les différents genres de jeux.
5. Lister les différents genres de jeux et les trier par nombre de jeux décroissant.
6. Quelle est la moyenne des prix (`price_usd`, en centimes) des jeux ?
7. Quelle est la moyenne des prix (`price_usd`) des jeux pour chaque plateforme (`platforms`) ?
8. Donner le nombre de jeux par plateforme.
9. Donner le prix le plus cher par plateforme.
