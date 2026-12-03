---
title: "Elasticsearch"
subtitle: "Une base de données optimisée pour la recherche full-text"
type: "1_course"
level: 4
weight: 4
slides: true
cover: "images/elasticsearch_cover.jpg"
---

Elasticsearch (2010) est une base de données NoSQL orientée Document, mais c'est avant tout un moteur d'**indexation**
et de recherche basé sur Apache Lucene (1999).

Elasticsearch offre des fonctionnalités de recherche **full-text** avec une interface **HTTP** et des documents au
format **sans schéma** (attention néanmoins aux types, contrairement à MongoDB).

Elasticsearch est développé par l'entreprise [Elastic.co](https://www.elastic.co/fr/) (sous triple licence ELv2 / SSPL / AGPLv3 — son fork 100% Apache 2.0 maintenu par AWS et la Linux Foundation s'appelle **OpenSearch**) et fait intégralement partie de la stack **ELK** (Elasticsearch, Logstash, Kibana).

- Logstash : **ETL** avec une syntaxe Ruby.
- Kibana : Interface graphique
- Beats : Outil de transfert d'information (E de l'ETL)

---

## C'est quoi un ETL ??? 🤔

{{< reveal >}}
- Extract, Transform, Load
- **Outil d'extraction de donnée, de mise en forme et de chargement vers d'autres systèmes.**
{{< /reveal >}}

---

## Qui utilise Elasticsearch ?

Uber, Ebay, Github, Orange, Airbus, Walmart, Le ministère des
armées [et pleins d'autres...](https://www.elastic.co/fr/customers/)

---

## Protocole de communication

Elasticsearch a mis en place une interface de communication basée sur le **protocole HTTP** communément appelé **REST**.

> Il suffit donc de faire une requête HTTP vers Elasticsearch pour interagir avec. Donc pas besoin de bibliothèques
> Elasticsearch, juste savoir faire une requête HTTP dans le langage de votre choix.
>
> En cas d'oubli, voici une ressource sur le [protocole HTTP](https://developer.mozilla.org/fr/docs/Web/HTTP/Overview) ⬅️
>
> Et j'ai même [un cours HTTP](/courses/fr-symfony/3-http/) ⬅️

---

## Exemple de requêtes

Pour récupérer les informations d'un serveur Elasticsearch, il suffit de faire…

```
GET /
```

```json
    {
  "name": "04059128e133",
  "cluster_name": "docker-cluster",
  "cluster_uuid": "monTMVKkR4-b5fDXuzt_MA",
  "version": {
    "number": "8.4.2",
    "build_flavor": "default",
    "build_type": "docker",
    "build_hash": "89f8c6d8429db93b816403ee75e5c270b43a940a",
    "build_date": "2022-09-14T16:26:04.382547801Z",
    "build_snapshot": false,
    "lucene_version": "9.3.0",
    "minimum_wire_compatibility_version": "7.17.0",
    "minimum_index_compatibility_version": "7.0.0"
  },
  "tagline": "You Know, for Search"
}
```

---

## Quelques termes techniques

### Index

Collection de documents définis sous une même structure

### Document

Entrée dans la base de données.

### Shard / Replica

Un index est découpé en **shards** (partitions horizontales, chacune étant une instance Lucene indépendante).
- **Primary shard** : partition principale qui reçoit les écritures.
- **Replica shard** : copie complète d'un primary shard qui assure la haute disponibilité **et** participe aux requêtes de lecture.

### Mapping (`text` vs `keyword` & types)

Le mapping définit le schéma de l'index : les types de chaque champ et la façon dont ils sont analysés.

- **`text`** : analysé, découpé en mots (*tokens*), mis en minuscules -> idéal pour la **recherche full-text** (`match`), mais non agrégeable directement.
- **`keyword`** : stocké tel quel sans découpage -> idéal pour le **filtrage exact** (`term`), le **tri** et les **agrégations**.
- **`date`**, **`integer`**, **`float`**, **`geo_point`** (coordonnées latitude/longitude pour les recherches par rayon `geo_distance`).

---

## Requêtes simples

{{< columns >}}
{{< column width="50%" >}}
### Créer un document

Si l'index n'existe pas, il est créé automatiquement avec un mapping par défaut.

```json
POST /mon_index/_doc
{
  "content": "Voyez ce koala fou qui mange des journaux et des photos dans un bungalow.",
  "type": "pangram",
  "age": 27
}
```

```json
{
  "_index": "mon_index",
  "_id": "AZl1THwBoGN1g7oxL3LY",
  "_version": 1,
  "result": "created",
  "_shards": {
    "total": 2,
    "successful": 1,
    "failed": 0
  },
  "_seq_no": 0,
  "_primary_term": 1
}
```
{{< /column >}}

{{< column width="50%" >}}
### Créer/modifier un document avec un id

```json
PUT /mon_index/_doc/42
{
  "content": "Hier, au zoo, j'ai vu dix guépards, cinq zébus, un yak et le wapiti fumer.",
  "type": "pangram",
  "age": 31
}
```

```json
{
  "_index": "mon_index",
  "_id": "42",
  "_version": 1,
  "result": "created"
}
```
{{< /column >}}
{{< /columns >}}

### Supprimer un document

```
DELETE /mon_index/_doc/42
```

```json
{
  "_index": "mon_index",
  "_id": "42",
  "_version": 4,
  "result": "deleted"
}
```

---

## Effectuer une recherche sur un index

{{< columns >}}
{{< column width="50%" >}}
### Tout lister (`match_all`)

```json
GET /mon_index/_search?size=100
{
  "query": {
    "match_all": {}
  }
}
```
{{< /column >}}

{{< column width="50%" >}}
### Filtrage exact (`term` sur `.keyword`)

```json
GET /mon_index/_search?size=100
{
  "query": {
    "term": {
      "type.keyword": "pangram"
    }
  }
}
```

{{< small-text >}}
Utilisez `match` sur un champ `text` (analysé) et `term` sur un champ `keyword` (valeur exacte, sensible à la casse).
{{< /small-text >}}
{{< /column >}}
{{< /columns >}}

- [Search API](https://www.elastic.co/guide/en/elasticsearch/reference/current/search-search.html)
- [Query DSL](https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl.html)
- [Aggregations](https://www.elastic.co/guide/en/elasticsearch/reference/current/search-aggregations.html)

---

## Requêtes Full-Text avancées (BM25)

Elasticsearch calcule un **score de pertinence (`_score`)** pour chaque document grâce à l'algorithme **BM25** (fréquence du mot dans le document vs rareté dans l'index).

{{< columns >}}
{{< column width="50%" >}}
### `bool` : `must` vs `filter`

```json
POST /boardgames/_search
{
  "query": {
    "bool": {
      "must": [
        { "multi_match": {
            "query": "zombie survival",
            "fields": ["name^3", "description"],
            "fuzziness": "AUTO"
        }}
      ],
      "filter": [
        { "range": { "playing_time": { "lte": 60 } } },
        { "term": { "mechanics": "Cooperative Game" } }
      ]
    }
  },
  "highlight": { "fields": { "description": {} } }
}
```
{{< /column >}}

{{< column width="50%" >}}
- **`must`** : contribue au `_score` (pertinence textuelle).
- **`filter`** : filtre strict oui/non, **sans impact sur `_score`** et mis en cache automatiquement par ES.
- **`name^3`** : donne 3× plus de poids à une correspondance dans le titre que dans la description.
- **`fuzziness`** : tolère les fautes de frappe (distance de Levenshtein).
- **`highlight`** : renvoie les extraits correspondants entourés de `<em>...</em>`.
{{< /column >}}
{{< /columns >}}

---

## Au-delà des mots-clés : la pertinence sur-mesure

Un moteur de recherche moderne ne se limite pas au texte exact (cf. *Relevant Search*) :

- **Recherche phonétique (par son)** : des analyseurs comme **Soundex** ou **Double Metaphone** encodent les mots selon leur prononciation — on retrouve *« Schwarzenegger »* en tapant *« Shwarzeneger »* ou *« Smith »* en tapant *« Smyth »*, même quand `fuzziness` échoue.
- **Proximité numérique & temporelle (*decay functions*)** : au lieu d'un filtre binaire brutal (`prix <= 50 €`), on note plus haut ce qui est **proche** d'une cible (ex. *« un jeu d'environ 45 min »*, *« un article récent »* ou *« un concert près d'Annecy »* via une courbe gaussienne).
- **Analyse linguistique** : *stemming* (`manger` / `mangé` / `mangeons`), suppression des mots vides (*stopwords*) et dictionnaires de **synonymes** métier.

---

## Les limites du Full-Text & la Recherche Vectorielle

Le Full-Text (BM25) est **lexical** : il compare des **mots**, pas du **sens**.
Si un utilisateur cherche *« un jeu coopératif contre une épidémie mondiale »* mais que la fiche du jeu dit *« virulent diseases breaking out across the globe »*, BM25 ne fait pas le lien. Il renvoie quand même des centaines de résultats, **mais hors sujet** : les fiches qui partagent par hasard quelques mots de la phrase (`un`, `une`, `jeu`…).

---

## La vectorisation : des mots dans un espace géométrique

{{< columns >}}
{{< column width="45%" >}}
Un modèle d'IA (*embedding*) transforme chaque mot ou phrase en **coordonnées** (un vecteur de ex. **384 nombres**) dans un espace où **proximité = proximité de sens** :

- Les concepts liés se regroupent en **amas (*clusters*)** : `Chien`, `Chat`, `Chiot` sont voisins, loin de `Voiture` et `Camion`.
- Les relations de sens deviennent géométriques : `Roi − Homme + Femme ≈ Reine`.
- **Similarité cosinus** : plus l'angle θ entre deux vecteurs est petit (`cos ≈ 1`), plus leur sens est proche — **même dans deux langues différentes**.
- Index **HNSW** : retrouve les **k plus proches voisins (`kNN`)** en quelques millisecondes sans tout parcourir.
{{< /column >}}

{{< column width="55%" >}}
{{< figure src="images/vector_space.svg" alt="Projection d'ensembles de mots dans un espace vectoriel" width="100%" align="center" >}}
{{< /column >}}
{{< /columns >}}

---

## Vectoriel (`dense_vector` / `knn`) & Recherche Hybride

{{< columns >}}
{{< column width="50%" >}}
### 1. Mapping du vecteur

```json
{
  "mappings": {
    "properties": {
      "name": { "type": "text" },
      "embedding": {
        "type": "dense_vector",
        "dims": 384,
        "index": true,
        "similarity": "cosine",
        "index_options": { "type": "int8_hnsw" }
      }
    }
  }
}
```

{{< small-text >}}
`int8_hnsw` quantifie les flottants sur 8 bits : ÷4 en RAM pour une perte de précision négligeable.
{{< /small-text >}}
{{< /column >}}

{{< column width="50%" >}}
### 2. Recherche Hybride (BM25 + kNN)

```json
POST /boardgames/_search
{
  "query": {
    "match": {
      "description": { "query": "cooperative", "boost": 0.3 }
    }
  },
  "knn": {
    "field": "embedding",
    "query_vector": [0.012, -0.044, "... (384 valeurs)"],
    "k": 10,
    "num_candidates": 100,
    "filter": { "range": { "playing_time": { "lte": 60 } } },
    "boost": 0.7
  }
}
```

{{< small-text >}}
L'hybride combine la précision des mots-clés exacts (BM25) et la compréhension du sens (`knn`).
{{< /small-text >}}
{{< /column >}}
{{< /columns >}}

---

# Cas d’usage

- Dans quels cas utilise-t-on Elasticsearch ?
    - Moteurs de recherche **full-text** (pertinence, tolérance aux fautes de frappe `fuzziness`, synonymes)
    - Centralisation et analyse de **logs** / observabilité (stack ELK)
    - Agrégations analytiques rapides et recherche **géospatiale** (`geo_distance`)
    - En complément d'une base relationnelle (index de recherche synchronisé, rarement comme unique source de vérité)
