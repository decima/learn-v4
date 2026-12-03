---
title: "TP - Elasticsearch (Full-Text, Facettes & Vectoriel)"
type: "2_exercise"
level: 4
weight: 4
slides: false
---

## Ressources

- **Serveur Elasticsearch distant** : `https://es.h91.co`
- **Console Kibana (Dev Tools)** : `https://kibana.h91.co`
- **Service d'embeddings distant (pour l'Exercice 3)** : `https://embeddings.h91.co` (interface web + endpoint `POST /embed`)

{{< callout type="note" >}}
**En local (stack Docker `tp-infra`)** :
- Elasticsearch : `http://localhost:9200`
- Kibana Dev Tools : `http://localhost:5601/app/dev_tools#/console`
- Service d'embeddings : `http://localhost:8085` (endpoint `POST /embed`)

Toutes les requêtes de ce TP peuvent être exécutées directement dans **Kibana -> Dev Tools -> Console** ou via `curl`.
{{< /callout >}}

---

{{< callout type="tip" >}}
**Sans installation** : ouvrez `04_tp_elasticsearch.ipynb` dans votre dossier du [playground](https://playground.h91.co) et écrivez directement vos requêtes HTTP. Le format est celui de la console Kibana.
{{< /callout >}}

## Le jeu de données : `boardgames` (BoardGameGeek complet)

L'index `boardgames` contient l'intégralité du catalogue **BoardGameGeek** (~21 600 jeux de société) avec leurs descriptions complètes et un vecteur sémantique multilingue (384 dimensions, modèle `paraphrase-multilingual-MiniLM-L12-v2`).

Principaux champs de l'index `boardgames` :

| Champ | Type Elasticsearch | Usage |
|---|---|---|
| `bgg_id` | `integer` | Identifiant BoardGameGeek |
| `name` | `text` + `name.keyword` | Nom du jeu (full-text et tri/exact) |
| `description` | `text` | Description longue du jeu (en anglais) |
| `year_published` | `integer` | Année de sortie |
| `min_players` / `max_players` | `integer` | Nombre de joueurs min / max |
| `playing_time` | `integer` | Durée moyenne d'une partie (minutes) |
| `min_age` | `integer` | Âge minimum recommandé |
| `categories` | `keyword` (tableau) | Thèmes (`Fantasy`, `Economic`, `Medical`, `Card Game`...) |
| `mechanics` | `keyword` (tableau) | Mécaniques (`Cooperative Game`, `Deck Building`, `Worker Placement`...) |
| `designers` / `publishers` | `keyword` (tableau) | Auteurs et éditeurs |
| `rating_average` / `bayes_average` | `float` | Note moyenne BGG (sur 10) |
| `users_rated` / `owned` / `rank` | `integer` | Popularité et classement BGG |
| `embedding` | `dense_vector` (384 dims, `int8_hnsw`, `cosine`) | Vecteur sémantique du jeu |

---

## Exercice 1 — Recherche Full-Text & Pertinence (BM25)

1. Inspectez le mapping de l'index (`GET /boardgames/_mapping`) et comptez le nombre total de jeux (`GET /boardgames/_count`).
2. Recherchez les jeux dont le `name` contient `"Catan"` avec une requête `match`. Comparez le résultat si vous utilisez `term` sur `name` vs `term` sur `name.keyword` — pourquoi les résultats diffèrent-ils ?
3. Effectuez une recherche multi-champs (`multi_match`) pour `"dragon dungeon"` sur `name` et `description`, en donnant **3× plus de poids** au titre (`name^3`). Limitez les champs retournés avec `_source` (`name`, `year_published`, `rating_average`).
4. Testez la tolérance aux fautes de frappe (`fuzziness: "AUTO"`) en cherchant `"Pandemik"` ou `"Carcassone"` sur le champ `name`.
5. Recherchez les jeux mentionnant `"zombie"` dans `description` et activez **`highlight`** afin de récupérer les extraits où le mot apparaît mis en évidence.

---

## Exercice 2 — Filtres combinés (`bool`) & Facettes (Agrégations)

### Requêtes combinées (`bool`)

1. Trouvez les jeux **jouables à 2 joueurs** (`min_players <= 2` et `max_players >= 2`), d'une durée **≤ 45 minutes**, sortis **à partir de 2015**, ayant la mécanique `"Cooperative Game"`, triés par `bayes_average` décroissant.

   {{< callout type="tip" >}}
   Utilisez une clause `filter` (et non `must`) pour tous les critères numériques/exacts afin de profiter du cache Elasticsearch.
   {{< /callout >}}
2. Trouvez les jeux de catégorie `"Science Fiction"` dont la description parle de `"mars"` ou `"space"`, **mais qui ne sont PAS** des `"Card Game"` (`must_not`).

### Agrégations (une seule requête par question, pensez à `size: 0`)

3. Quel est le **top 10 des mécaniques (`mechanics`)** les plus fréquentes dans tout le catalogue ?
4. Quelles sont les **statistiques (`stats`)** sur `rating_average` et `playing_time` pour les jeux ayant au moins 500 votes (`users_rated >= 500`) ?
5. Combien de jeux ont été publiés **par décennie** entre 1950 et 2029 (`histogram` d'intervalle `10` sur `year_published`) ?
6. Pour chacune des **5 catégories les plus populaires**, affichez le **jeu le mieux classé** (plus petit `rank` > 0) avec son nom et sa note (`terms` + sous-agrégation `top_hits`).

---

## Exercice 3 — Recherche Vectorielle (`knn`) & Recherche Hybride

{{< callout type="important" >}}
Les descriptions de `boardgames` sont en **anglais**, mais le modèle d'embedding (`paraphrase-multilingual-MiniLM-L12-v2`) est **multilingue (FR/EN)**. Vous pouvez donc formuler vos requêtes sémantiques **en français** !
{{< /callout >}}

### 1. Constater les limites du Full-Text (BM25)

Lancez une requête `multi_match` classique sur `name` et `description` avec la phrase française :
> *"coopérer pour guérir quatre maladies avant qu'elles ne se propagent"*

Combien de résultats pertinents obtenez-vous ? Pourquoi ?

### 2. Générer le vecteur de votre requête

Utilisez soit l'interface web sur `https://embeddings.h91.co` (ou en local `http://localhost:8085`), soit `curl` :

```bash
curl -s -u ":MOT_DE_PASSE" -X POST https://embeddings.h91.co/embed \
  -H "Content-Type: application/json" \
  -d '{"text": "coopérer pour guérir quatre maladies avant qu'\''elles ne se propagent"}'
```

*(En local avec `tp-infra`, remplacez `https://embeddings.h91.co` par `http://localhost:8085` et retirez `-u`.)*

### 3. Lancer une recherche vectorielle pure (`knn`)

Utilisez le vecteur obtenu dans une requête `knn` sur le champ `embedding` (`k: 10`, `num_candidates: 100`) :

- Quel jeu arrive dans le top 3 ?
- Testez 2 autres requêtes purement sémantiques en français sans jamais nommer le jeu :
  - *"construire des lignes de train à travers les villes d'un continent"*
  - *"enquêter sur un meurtre dans un manoir avec des suspects"*

{{< callout type="tip" title="Raccourci `EMBED` (notebook uniquement)" >}}
Une fois le premier vecteur généré à la main, `"query_vector": "EMBED(votre phrase)"` fait l'appel à `/embed` à votre place. Ce n'est **pas** une fonction Elasticsearch : elle n'existe ni dans Kibana, ni dans votre projet.
{{< /callout >}}

### 4. Vectoriel filtré & Recherche Hybride

1. **Vectoriel + Filtre** : reprenez une de vos requêtes `knn` en ajoutant un `filter` dans le bloc `knn` pour ne garder que les jeux d'une durée **≤ 45 minutes** et ayant une note `rating_average >= 7.0`.
2. **Recherche Hybride (BM25 + kNN)** : construisez une requête qui combine à la fois :
   - un bloc `query` (ex: `match` sur `description` avec `boost: 0.3`),
   - et un bloc `knn` (sur `embedding` avec `boost: 0.7`).
   Comparez l'ordre des résultats et les `_score` entre BM25 seul, `knn` seul et l'hybride.

---

## Exercice 4 (Bonus) — Recherche Géospatiale (`festivals`)

L'index `festivals` (7 283 festivals en France, issus de `data.gouv.fr`) contient un champ `geocodage_xy` de type `geo_point` ainsi que `nom_du_festival`, `discipline_dominante`, `region_principale_de_deroulement`, `annee_de_creation_du_festival` et `site_internet_du_festival`.

1. Quels sont les festivals situés à **moins de 100 km d'Annecy** (`lat: 45.904775, lon: 6.124210`) ?
2. Afficher les festivals de la région **Bretagne** qui n'ont **pas de site web** renseigné (`must_not` + `exists`).
3. En partant du centre de **Paris** (`lat: 48.85, lon: 2.35`), utilisez une agrégation `geo_distance` pour compter les festivals dans 3 anneaux (`< 100 km`, `100–250 km`, `250–500 km`) avec, pour chaque anneau, la répartition par `discipline_dominante`.
