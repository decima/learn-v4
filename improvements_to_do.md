# Améliorations du cours à faire (`improvements_to_do.md`)

Audit complet du dépôt `decima/learn.henri.run` (branche `feat/2026-courses-update`), priorisé pour tes cours de **la semaine prochaine** (**Structures de données** et **Bases de données**), puis le reste des modules (**Symfony**, **POO**, **Formations CCI**, **Guides**, **À propos**).

Légende des priorités :
- **P0 — Critique / Bloquant** : à corriger **avant la semaine prochaine** (sécurité / vie privée, TP qui plante, code faux ou contradiction bloquante).
- **P1 — Important** : gros impact pédagogique ou technique, à faire rapidement.
- **P2 — Finition** : orthographe, cohérence, polish.

---

## 🚨 P0 — Sécurité, Vie Privée & Infrastructure (À corriger en priorité absolue)

- [ ] **[VIE PRIVÉE CRITIQUE] Purger `content/resources/db/netflix-report.zip` du dépôt Git public** (`content/courses/fr-databases/evaluation.md:41`)
  - L'archive actuellement committée sur GitHub public contient ton export RGPD Netflix personnel non anonymisé : nom complet, email perso, téléphone mobile, historique PayPal (`PAYMENT_AND_BILLING/BillingHistory.csv`), adresses IP de connexion/streaming (`IP_ADDRESSES/`), profils familiaux (`PROFILES/Profiles.csv`), messages et clickstream.
  - **Action** : remplacer l'archive par un jeu anonymisé/synthétique ne contenant que `ViewingActivity.csv` (avec faux noms de profils), réécrire l'historique Git (`git filter-repo`) et pointer `evaluation.md:41` vers `/resources/db/netflix-report.zip`.
- [ ] **[VIE PRIVÉE] Email personnel en dur et numéro de téléphone public**
  - `content/guide/traefik_fr.md:59,157` et `content/courses/fr-symfony/tp/tp2/part1.md:62` : `h.larget@gmail.com` en dur (les étudiants qui copient-collent la config Traefik enregistrent leurs certificats Let's Encrypt sur ton mail). Remplacer par `votre-email@example.com`.
  - `content/about/contact.md:45` : numéro de mobile perso en clair sur un site public indexable — à vérifier si c'est assumé ou à retirer au profit de Discord/email.
  - `content/courses/fr-data-struct/exercices/2_tp_formats.md:30-38` : date de naissance réelle + prénom du conjoint en clair dans l'exemple.
- [ ] **[INFRA BLOQUANT] Bug de port dans `tp-infra` (`18085` vs `8085`)**
  - `tp-infra/seeds/seed_elasticsearch_dnd5e_fr.py:16` et `tp-infra/search-lab/server.py:23` utilisent `http://localhost:18085` par défaut, alors que `docker-compose.yml:167-169`, `.env.example:26`, `embedder/server.py:14`, `seed_elasticsearch_boardgames.py:18` et `4_tp_elasticsearch.md` utilisent **`8085`**. Comme `seed_all.py:17` lance `dnd5e_fr` par défaut, `python3 -u seeds/seed_all.py` plante.
  - **Action** : aligner sur `8085` partout (et documenter `dnd5e_fr`, `search-lab` et `redis-arena` dans `tp-infra/README.md`).
- [ ] **[INFRA SÉCURITÉ] Services exposés sans authentification dans `tp-infra/docker-compose.yml`**
  - Ligne `114` : `ME_CONFIG_BASICAUTH: "false"` sur `mongo-express` connecté en `admin` → si exposé sans auth reverse-proxy, accès root MongoDB ouvert à tous.
  - Ligne `132` : `xpack.security.enabled: "false"` sur Elasticsearch/Kibana → sans proxy/rôles étudiants en lecture seule, n'importe qui peut lancer `DELETE /*`.

---

## 🧱 Module 1 — Structures de données (`content/courses/fr-data-struct/`) — *Cours la semaine prochaine*

### P0 — À corriger avant la séance
- [ ] **`1_data_types.md:156` — Erreur technique Go (slice vs tableau)** : sous *Tableaux (« contigus en mémoire »)*, `type ages []int` définit un **slice** dynamique, pas un tableau de taille fixe (`[5]int`), et la casse `ages` est incohérente avec `Age`/`Pi`/`Person`. Corriger en `type Ages [5]int` ou préciser la nuance tableau vs slice.
- [ ] **`2_formats.md:208,210` — Rendu cassé sur le site** :
  - Ligne 210 : `($2^7 = 128$)` s'affiche en brut car KaTeX/MathJax n'est pas chargé → remplacer par `(2<sup>7</sup> = 128)`.
  - Ligne 208 : `***American Standard Code** for **Information Interchange* - 1961**` produit du HTML cassé → corriger les astérisques.
- [ ] **`presentation_datastruct.md:54-70` — Balise `<reveal>` non fermée** : un `<reveal>` ouvert ligne 54 n'est jamais fermé avant celui de la ligne 64 → ferme le premier ligne 63. Vérifier aussi que le QR code / lien court `https://henri.run/r/0h5` (lignes 22-24) pointe bien vers un questionnaire ouvert pour 2026-2027.
- [ ] **`exercices/2_tp_formats.md:174` — `---` à l'intérieur de `<columns>`** : coupe le bloc colonnes en deux slides dans le thème Hugo (et perturbe Pandoc). Remplacer par une ligne vide ou `<hr/>`.
- [ ] **`exercices/3_tp_list_trees_graphs.md:47,63,119,141-145,368` — Erreurs de code bloquantes en TP** :
  - Ex1 PHP (lignes 47 & 63) : manque `<?php` et fermeture du bloc avec **4 backticks** au lieu de 3.
  - Ex2 PHP (ligne 119) : `echo $mainQueue` sans `;` → *Parse Error* au copier-coller.
  - Ex3 PHP (lignes 141, 145) : `fgetcsv($file)` sans paramètre `$escape` génère **1 001 warnings `Deprecated`** en PHP 8.4/8.5 (et `fclose($file);` manque) → `fgetcsv($file, null, ",", "\"", "")`.
  - Aide Go (ligne 368) : commentaire dit `ci-dessus` alors que l'import est `ci-dessous` (ligne 369). Vérifier que `github.com/school-of-decima/gotools` et `school-of-decima/php-tools` fonctionnent bien avec Go 1.24+ / PHP 8.4-8.5.
- [ ] **`exercices/eval_fr_data_struct.md:18-19 vs 71` — Incohérence d'énoncé vs barème** : la ligne 18 dit `(ex : game.xml)` comme si XML était optionnel, alors que le barème (ligne 71) note `/5` sur *« Respect strict des formats JSON, XML et Markdown »*. Rendre le format XML explicitement obligatoire dans la consigne.

### P1 — Fort impact pédagogique
- [ ] **`1_data_types.md:115-171`** : `string` est utilisé dans `Person struct` et testé dans TP1 sans jamais être présenté ; expliquer brièvement `uint8`/`rune` (Go) et illustrer le warning flottant (`0.1 + 0.2 !== 0.3` → stocker l'argent en centimes entiers, directement utile pour TP1 `money: 857.65€`).
- [ ] **`2_formats.md`** :
  - Section JSON (lignes 380-400) trop courte (1 ligne) alors que JSON est central en TP2 et à l'évaluation : ajouter type MIME `application/json`, règles strictes (guillemets doubles, pas de virgule finale, pas de commentaires) et tableau avantages/inconvénients.
  - TOML (lignes 519-520) décrit comme *« Très jeune et non adopté »* — en 2026 c'est le standard de Python (`pyproject.toml`), Rust (`Cargo.toml`) et Hugo (`hugo.toml`).
  - SVG (lignes 122-137) : `height=""` invalide et le code affiché ne correspond pas à l'aperçu (un `<rect>` en plus dans l'aperçu).
  - TSV (lignes 360-363) : exemple avec espaces et guillemets au lieu de vraies tabulations sans guillemets ; tableau CSV (ligne 374) liste *Simple* à la fois en avantage et en inconvénient.
  - Vidéo (lignes 158-185) : confond interface/signal vidéo (HDMI) et conteneur/codec fichier (MP4/WebM/H.264/AV1) ; moderniser la liste (`.webm`, `.mkv`, `.flac`, `.opus`).
- [ ] **`3_list_trees_graphs.md:71-87,413-415`** : préciser explicitement que la recherche dichotomique (`binarySearch`) exige un **tableau trié** ; distinguer tableau statique vs dynamique dans le tableau Big O (`O(1) amorti` en fin = dynamique).
- [ ] **`exercices/1_tp_data_types.md:16-23`** : préciser le formalisme attendu dans l'Ex1 (pseudo-code, struct Go, JSON Schema, UML ?).
- [ ] **`exercices/2_tp_formats.md:16,61,200`** : `(HINT: exercice 1)` renvoie en fait à l'Ex1 du **TP1** ; expliquer *pourquoi* découper l'Ex3 en plusieurs JSON (normalisation clients/produits/commandes) ; clarifier la consigne Ex7 (« en Markdown pour obtenir un rendu équivalent au HTML »).
- [ ] **`exercices/3_tp_list_trees_graphs.md:171,214`** : préciser `pour n >= 1` (`id = 0` est la racine sans parent) ; corriger `du tableau` → `de l'arbre` (ligne 214).
- [ ] **`exercices/eval_fr_data_struct.md:14,46-47`** : corriger la syntaxe lien `[bibl.remz.ca](https://bibl.remz.ca/ "_blank")` (vérifier si le site est encore en ligne) et préciser ce qui est attendu pour « avec des images » dans le Markdown généré.

### P2 — Relecture & polish
- [ ] Corriger l'orthographe dans le module : `graphs` → `graphes` (`3_list_trees_graphs.md:2`, `3_tp_list_trees_graphs.md:2`), `Idée reçues` → `Idées reçues`, `la W3C` → `le W3C`, `est appelé est LEAF`, `dangeureux`, `addresse postable`, `data_sructures_tp2`, `votre cde ici`, `Cran-Gevrier 74960` (et non `74000`), moderniser les scénarios COVID 2020/2021 du TP1 Ex6-7, aligner les titres du plan dans `presentation_datastruct.md:60-62`.

---

## 🗄️ Module 2 — Bases de données (`content/courses/fr-databases/`) — *Cours la semaine prochaine*

### P0 — À corriger avant la séance (surtout cohérence avec `tp-infra`)
- [ ] **`exercices/3_tp_mongodb.md:13-45` — Trois pièges bloquants en TP** :
  - **Authentification manquante** : `tp-infra/init/mongo/01-init.js` active l'auth sur `admin`, mais le TP ne donne ni login/mot de passe ni `?authSource=admin` (ni l'URL locale `localhost:27017` / Mongo Express `localhost:8082`, alors que le texte parle de `compass.henri.run`).
  - **Piège `dayjs()` sur `solarsystem.csv`** : les dates sont en `DD/MM/YYYY` + 23 lignes au format année seule (`2003`) → `dayjs()` sans plugin `customParseFormat` inverse jour/mois ou échoue sur Q7 (`2000-2004`). L'indiquer explicitement.
  - **Dataset `steamdb.json` (177 Mo)** : lien vers une page blob GitHub externe + incohérence de casse (`steamdb.json` vs `steam.json` vs `Steam.json`) → risque de saturation réseau/RAM pour 25 étudiants. Héberger un extrait plus léger ou pré-seeder dans `tp-infra`.
- [ ] **`exercices/5_tp_neo4j.md:12-13,49-53,85-118` — Quatre bloquants en TP** :
  - Retirer le bout de mot de passe en clair (`******2K`, ligne 13) et **tester avant cours** que l'utilisateur `students` sur DozerDB peut bien se connecter, faire `CREATE DATABASE votre_nom` et lire `lego` (`seed_neo4j_lego.py:67-80` ignore silencieusement les erreurs RBAC).
  - **Manque `:use lego`** au début de l'Ex2 (les étudiants restent sur leur base perso de l'Ex1 et trouvent 0 nœud) + **schéma du graphe non documenté** (ajouter les labels/relations ou `CALL db.schema.visualization()`).
  - Q7 demande `ID` alors que la propriété s'appelle `set_num`.
  - **Tableau de résultat attendu Q9 (lignes 113-116)** : répète **4 fois exactement la même ligne** (`Plate Round 1 x 1 with Solid Stud | 1 | White`).
- [ ] **`exercices/4_tp_elasticsearch.md:11,81,84` — URL distante manquante pour l'embedder** : ES et Kibana donnent `henri.run` + `localhost`, mais le service d'embeddings ne donne que `http://localhost:8085` → les étudiants connectés au serveur distant auront `Connection refused`. Ajouter l'URL distante (ex. `https://embedder.henri.run`).
- [ ] **`exercices/2_tp_redis.md:38,49,114-116` — Consignes contradictoires / cas limite** :
  - « sans utiliser de variables » est impossible en `node-redis` avec `RPOP`+`RPUSH` → reformuler « sans tableau JS intermédiaire (uniquement des listes Redis) ».
  - `superheroes.json` a **165 héros avec `durability: null`** (et 302 sans `race`) : prévoir une valeur par défaut pour `durability` comme pour `combat` (et remplacer « la force » par « le score `combat` »).
- [ ] **`mongodb.md:37-40` — Exemple de connexion incomplet** : `new MongoClient(...)` oublie `await client.connect()`, l'import et `?authSource=admin`.
- [ ] **Vérifier avant cours les QR codes / liens courts** : `https://henri.run/r/trQ` (`presentation_databases.md:40-42`) et `https://henri.run/r/OTc` (`conclusion.md:290-291`), ainsi que les dépôts squelettes `henri-corp/tp-redis-js-skeleton` et `henri-corp/tp-mongodb-js-skeleton`.

### P1 — Fort impact pédagogique
- [ ] **Ajouter les URLs locales Docker (`tp-infra`) dans TOUS les TPs** (`1_tp_postgresql.md`, `2_tp_redis.md`, `3_tp_mongodb.md`, `5_tp_neo4j.md`), comme c'est déjà bien fait dans `4_tp_elasticsearch.md`.
- [ ] **`exercices/1_tp_postgresql.md`** :
  - Préciser de se connecter d'abord sur la base `postgres` avant `CREATE DATABASE votrenom`.
  - Avertir sur deux pièges réels du dataset `space_travel` : `ORDER BY rotation_period DESC` met les `NULL` en premier sous Postgres (`NULLS LAST`) ; `birth_year` est du texte `'72BBY'`/`'41.9BBY'` (ordre inversé !).
  - Dans `imdb`, Q11 sépare `actor` et `actress` dans `principals.category` ; et Q12-13 (`Rocco Siffredi` / films adultes) mériteraient d'être remplacés par des acteurs grand public déjà présents dans `seed_imdb.py` (Clint Eastwood, Leonardo DiCaprio, Quentin Tarantino) pour rester pro en classe.
- [ ] **Combler les manques cours → TP (cheatsheets minimales)** :
  - `postgresql.md` : ajouter un mémo DDL/CRUD (`CREATE TABLE`, `INSERT`, `UPDATE`, `DELETE`, `ILIKE`, `NULLS LAST`) + supprimer l'en-tête raw `<?xml ...><!DOCTYPE svg ...>` (lignes 14-16).
  - `redis.md` : corriger ligne 65 (`LSET`/`LINSERT` existent, en `O(n)`) et mentionner `SELECT`, `TTL`/`EXPIRE`, `LRANGE`, `LLEN`, `SRANDMEMBER`, `ZRANGE ... REV WITHSCORES` (et remplacer `sendCommand` dans `2_tp_redis.md:154` par `zRangeWithScores`).
  - `mongodb.md` : préciser que les transactions multi-documents exigent un **Replica Set** (ne marchent pas en standalone dans `tp-infra`) ; montrer `$match` avant `$group` + `$unwind`/`$sort`/`$avg` (requis en TP3 Ex4).
  - `elasticsearch.md` : date `2010` (pas `2011`), mettre à jour les réponses JSON d'exemple (retirer `"_type": "_doc"` supprimé en ES 8.0), ne pas faire une requête `term` sur un champ `text` (lignes 216-223, contredit le TP4 Ex1 Q2), et supprimer/replacer la slide orpheline JSON tronquée aux lignes 351-381.
  - `neo4j.md` : ajouter les clauses Cypher utilisées dès le TP5 (`:use`, `WHERE`, `DISTINCT`, `WITH`, `ORDER BY`, `LIMIT`, `CALL db.schema.visualization()`).
- [ ] **`evaluation.md` (Netflix Viewer)** :
  - Harmoniser la taille d'équipe : `3 à 4` ici vs `3 max` dans `about/teamwork.md:4`.
  - Indiquer clairement comme **Bonus** la description de série (ligne 124) et la durée/année du film (ligne 135) qui ne figurent pas dans `ViewingActivity.csv` (dépendent de TMDB/OMDb).
  - Adapter les attentes/barème si un groupe tire Elasticsearch au sort (qui n'a pas de jointures pour les profils similaires).
  - Supprimer la puce vide `- ` ligne 166.
- [ ] **`conclusion.md`** : nommer le lien `[henri.run/r/tTL]` (ligne 46) ; harmoniser le statut OSI copyleft entre Elasticsearch AGPLv3 et Neo4j GPLv3 (ligne 16) ; corriger `XSLT` (*Transformations*, ligne 137) et `Measurement` (InfluxDB, ligne 222) ; actualiser `rankings.png` pour 2026.

### P2 — Relecture & polish
- [ ] Corriger les fautes récurrentes dans les cours et TPs BDD : `y-a-til`/`y’a t-il` → `y a-t-il`, `laissés pour contre qu'on n'a pas aborder` → `laissés-pour-compte qu'on n'a pas abordés`, `Elasticsearch à mis`, `language` → `langage`, `Protocol` → `Protocole`, `Hasmap` → `Hashmap`, `avant et après le tri` → `l'inversion`, `héro` → `héros`, `combatant` → `combattant`, anciens prénoms d'étudiants avec doublon `Thomas` dans `2_tp_redis.md:33,47`, dates incohérentes `2021`/`2023` dans `conclusion.md:232-245`.

---

## 📋 Déroulés pédagogiques CCI (`content/formations/CCI/`)

### P1
- [ ] **`formations/CCI/2/data-structures.md:145`** : relier *Evaluation - aventure textuelle* à `eval_fr_data_struct`.
- [ ] **`formations/CCI/2/databases.md:114,160,166,172`** : ajouter les liens vers `conclusion` (séance 6) et `evaluation` ; ajouter la **recherche vectorielle / hybride** à la séance 4 (et corriger `Rercherche` → `Recherche`, `Neo4J` → `Neo4j`) ; retirer `XQuery` (absent du cours `conclusion.md`) ou l'ajouter au cours.
- [ ] **`formations/CCI/_index.md` & `3/_index.md`** : retirer le placeholder `_En cours de réécriture..._` et lister le module Symfony en 3e année.

---

## 🐘 Module Symfony & PHP (`content/courses/fr-symfony/`)

### P0 — Bugs de code & liens cassés
- [ ] **`1-php.md:153,304,348`** : manque `:` dans `function addition(int $a, int $b) int{` ; `functionfoo()` collé ; `bar\B::class` faux dans `namespace App\foo` (aliasé `baz`, pas `bar`).
- [ ] **`4-http-foundation.md:42,229`** : `$_COOKIES` → `$_COOKIE` ; variable indéfinie `$filePath`.
- [ ] **`5-Annotations et Attributs.md:47,52`** : espaces manquants `useDoctrine\ORM\MappingasORM;` et `classMyEntity{ }`.
- [ ] **`6-doctrine.md:358,447,557`** : `$this->likes->add(post);` (manque `$`) ; `new \DateTime()` passé à un champ `?\DateTimeImmutable` (`TypeError`).
- [ ] **`7-twig.md:142`** : `{% for post in posts if post.active %}` supprimé en Twig 3 (`SyntaxError`) → remplacer par `posts|filter(p => p.active)`.
- [ ] **`tp/tp2/part1.md:22,60-77,276`** : lien cassé vers une vieille page `notion.so` (pointer vers `/guide/install_php_fr/`) ; marqueurs `**` littéraux dans des blocs de code bash et PHP.
- [ ] **`tp/tp3/1.md:32,60`** : images externes legacy `https://course.larget.fr/2020-2021/...` à héberger localement dans le dépôt.

### P1 — Contenu obsolète & cohérence
- [ ] **Moderniser les références obsolètes** : Symfony `^5.4` dans `2-composer.md` ; Doctrine Annotations supprimées en Symfony 7 / Doctrine ORM 3 (`5-Annotations et Attributs.md`, `tp2/part2.md`) ; `array` DBAL supprimé en DBAL 4 (`6-doctrine.md:175`) ; `ParamConverter` supprimé en Symfony 7+ (`tp3/3.md:42`, remplacer par `#[MapEntity]`) ; date limite figée `2026-03-01` dans `evaluation.md:77`.
- [ ] **`1-php.md`** : expliquer par écrit *pourquoi* `include_once`/`require_once` sont marqués **NON** (lignes 178-181) pour la lecture autonome ; corriger `Baidu = facebook chinois` (c'est un moteur de recherche, pas un réseau social) ; aligner PHP 8.4 vs 8.5 ; fermer correctement le bloc de code lignes 497-502 ; reconsidérer les exemples de sites adultes (`Aylo` / `Pornhub` dans `1-php.md:63` et `8-symfony.md:30`).
- [ ] **`evaluation.md`** : ajouter un **barème chiffré** par critère et résoudre la contradiction *« Respect du modèle MVC »* alors que `8-symfony.md:46-47` explique que Symfony n'est pas MVC.
- [ ] **`3-http.md:23,43-45`** : HTTP/3 (RFC 9114) = **2022** (pas 2018) et tourne sur QUIC/UDP (pas TCP).
- [ ] **`tp/todolist.md`** : rappeler explicitement les requêtes préparées PDO (SQLi), l'échappement HTML (XSS) et les requêtes POST pour les mutations.
- [ ] **`tp/tp3/2.md:30-34`** : inverser les cardinalités dans le schéma Mermaid (`User ||--o{ Reaction`, `Link ||--o{ Reaction`).

### P2
- [ ] Renommer `5-Annotations et Attributs.md` sans espaces/majuscules ; corriger les balises `</table>` manquantes (`7-twig.md:36,69`), doublon `addPost()` (`6-doctrine.md:284-292`), JSON invalide (`tp3/8.md:49,56`), et fautes (`franework`, `Squellette`, `u*n utilisateur à`, `chaque membres`).

---

## 🧩 Autres sections (`fr-poo/`, `guide/`, `about/`, config)

### P0
- [ ] **`content/courses/fr-poo/observer.md:26-28,39-48`** : noms de méthodes incohérents (`CreateAboutPolitics` défini vs `CreateNewsAboutPolitics` appelé), type de retour `App\News` qui résout en `App\App\News` dans `namespace App` (utiliser `self` ou `\App\News`), `;` manquant ligne 48.
- [ ] **`content/guide/install_php_fr.md:34`** : `apt install php8.5-common php8.5-cli` oublie `php8.5-sqlite3` (alors que la vérification ligne 137 teste `pdo_sqlite` et `sqlite3`) ainsi que les extensions Symfony (`xml`, `mbstring`, `curl`, `zip`, `intl`).

### P1
- [ ] **`content/courses/fr-poo/`** : le module ne contient qu'une seule page (`observer.md`) — soit l'étoffer, soit le masquer de la navigation principale en attendant.
- [ ] **`content/guide/traefik_fr.md`** : dashboard Traefik exposé sans BasicAuth (`api@internal`, lignes 89-97), image `traefik:v2.8.3` obsolète (2022), `containous/whoami` déprécié (`traefik/whoami`), titre `PhpPgAdmin` pour `pgAdmin 4`, tabulations YAML (lignes 302-304).
- [ ] **`content/guide/install_php_fr.md`** : résoudre la contradiction PHP 8.5 strict vs `8.4+` dans `1-php.md`, corriger la date Windows impossible (`2025-May-06`), et fournir un vrai alias dans la section Docker.

### P2
- [ ] **`hugo.toml:2`** : passer `languageCode = 'en-US'` à `'fr-FR'` ; corriger doublon section `6(b)(2)` dans `license.markdown:248-252` ; corriger `about/_index.md:25` (*« enseigner JQuery encore [en] 2022 »*).
