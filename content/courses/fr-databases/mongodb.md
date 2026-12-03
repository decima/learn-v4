---
title: "MongoDB"
subtitle: "Une base de données NoSQL orientée document."
type: "1_course"
level: 3
weight: 3
slides: true
cover: "images/mongodb_cover.jpg"
---

MongoDB (2009) est une base de données dite **NoSQL** orientée **Documents**.

MongoDB depuis sa version 4 supporte les transactions multi-documents **ACID**.

{{< callout type="note" >}}
Les transactions multi-documents dans MongoDB nécessitent un **Replica Set** (elles ne sont pas disponibles sur une instance *standalone* comme celle de l'infrastructure de TP). Les opérations sur un **document unique** restent atomiques par défaut.
{{< /callout >}}

L'idée derrière MongoDB est de stocker des Documents au format **BSON** (dérivé du format **JSON**) ; chaque entrée dans
MongoDB peut avoir une structure différente.

On ne parle pas de tables mais de **collections**, et un document peut contenir des sous-documents imbriqués (en profondeur).

**Il n'y a pas de contraintes de clés étrangères (`FOREIGN KEY`)** imposées par le moteur : on modélise les liens soit par **imbrication** (*embedding*), soit par **référence** (*referencing*, combinée à `$lookup` en agrégation si nécessaire).

---

## Qui utilise MongoDB ?

- Ebay
- Adobe
- Google
- Verizon
- Uber
- CoinBase
- Forbes
- Toyota....

---

Se connecter :

```js
import { MongoClient } from 'mongodb';

const client = new MongoClient(
  "mongodb://students:PASSWORD@localhost:27017/?authSource=admin"
);
await client.connect();
const database = client.db(process.env.MONGO_DB);
```

Sélectionner une collection :

```js
const collection = database.collection("item");
```

{{< columns >}}
{{< column width="50%" >}}
Insérer un document :

```js
const document = {name:"Bob", title:"Sponge"};
const result =await collection.insertOne(document);
console.log(result);
//{
//    acknowledged: true,
//    insertedId: new ObjectId("615a0fae76560d7e422b642e")
//}

```
{{< /column >}}

{{< column width="50%" >}}
Insérer un document par son id :

```js
const document = {name:"Bob", title:"Sponge","_id":"MON_ID"};
const result =await collection.insertOne(document);
console.log(result);
//{ acknowledged: true, insertedId: 'MON_ID' }
```

Par défaut, l'id est un **`ObjectId`**.
{{< /column >}}
{{< /columns >}}

---

{{< columns >}}
{{< column width="50%" >}}
Mettre à jour des propriétés de l'objet (ou en supprimer)

```js
const result =await collection.updateOne({_id:"MON_ID"},{
        $set: { title : "le bricoleur" },
        $unset: { name : 1 }
});
//{ acknowledged: true,
//  modifiedCount: 1,
//  upsertedId: null,
//  upsertedCount: 0,
//  matchedCount: 1 }
```
{{< /column >}}

{{< column width="50%" >}}
Supprimer une entrée

```js
const result =await collection.deleteOne( { status: "D" } )
// { acknowledged: true, deletedCount: 1 }
```
{{< /column >}}
{{< /columns >}}

[La documentation des opérations](https://docs.mongodb.com/manual/reference/method/js-collection/)

---

## Recherche

Lister tous les éléments

```js
const result =await collection.find({}).toArray()
```

Lister tous les éléments par filtre

```js
const result =await collection.find({name: "Bob"})
    .sort({name: 1 /* -1: DESC*/})
    .toArray()
// [{ _id: new ObjectId("615a0fae76560d7e422b642e"), name: 'Bob',title: 'Sponge' },{...}]

```

Récupérer le premier élément de la recherche

```js
const result =await collection.findOne({name: "Bob"})
// { _id: new ObjectId("615a0fae76560d7e422b642e"), name: 'Bob',title: 'Sponge' }
```

---

## Les filtres

Tous les filtres peuvent s'appliquer à des sous-champs

```
{"students.name": "Bob"}
```

[La liste complète des filtres avec des exemples](https://docs.mongodb.com/manual/reference/operator/query/#query-selectors)

---

# Agrégations (Pipeline)

L'agrégation est un **pipeline** d'étapes envoyées à la base. **L'ordre est primordial** car chaque étape transforme les documents issus de l'étape précédente (filtrer tôt avec `$match` améliore fortement les performances).

{{< callout type="note" >}}
🤔 Exemple : calculer le nombre de jeux Steam et le prix moyen en centimes (`price_usd`) par genre, triés par nombre de jeux décroissant.
{{< /callout >}}

```js
const result = await collection.aggregate([
    { $match: { kind: "steam" } },           // 1. Filtrer d'abord
    { $unwind: "$genres" },                     // 2. Éclater un champ tableau
    {
        $group: {                               // 3. Regrouper et calculer
            _id: "$genres",
            total: { $sum: 1 },
            avgPrice: { $avg: "$price_usd" }
        }
    },
    { $sort: { total: -1 } }                    // 4. Trier décroissant
]).toArray();
// [{ _id: 'Indie', total: 147685, avgPrice: 796.33 }, ...]
```

Pour en savoir plus :

- [Aggregation Pipeline Stages](https://docs.mongodb.com/manual/reference/operator/aggregation-pipeline/)
- [Aggregation Operators](https://docs.mongodb.com/manual/reference/operator/aggregation/)

---

## Modélisation : Embedding vs Referencing & Index

{{< columns >}}
{{< column width="50%" >}}
### Embedding (Imbrication)
On stocke les sous-données **directement dans le document** (ex: les lignes d'une commande dans la commande).
- Lecture en **1 seule requête**.
- Limite de taille d'un document BSON : **16 Mo**.
{{< /column >}}

{{< column width="50%" >}}
### Referencing (Références)
On stocke l'`_id` d'un document d'une autre collection (jointure possible côté pipeline avec `$lookup`).
- Utile pour les relations N-N ou les données partagées fréquemment mises à jour.
{{< /column >}}
{{< /columns >}}

{{< callout type="tip" >}}
Comme en SQL, sans index (`collection.createIndex({ name: 1 })`), MongoDB effectue un scan complet de la collection (`COLLSCAN`).
{{< /callout >}}

---

# Cas d’usage

Dans quels cas utilise-t-on MongoDB ?
- Lorsqu'on a un élément principal et des sous-informations fortement couplées (catalogue produit, profils, contenus CMS)
- Lorsqu'on a besoin d'un schéma flexible / évolutif entre les documents
- Lorsque les relations entre entités restent limitées (peu de jointures complexes)
