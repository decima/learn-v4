---
title: "Archive — Mini-projet : Titanic"
subtitle: "Ancien sujet d'évaluation Bases de données (2023-2024)"
weight: 30
type: "3_evaluation"
toc: true
hideSectionListing: true
---

{{< callout type="note" title="Ancien sujet archivé" >}}
Ce sujet correspond à l'ancien mini-projet d'évaluation du module **Bases de données** (2023-2024), remplacé par la suite par le projet *Netflix viewer*.
{{< /callout >}}

## Sujet

**Le Titanic** était un paquebot transatlantique britannique qui a fait naufrage dans l'océan Atlantique Nord en avril 1912 à la suite d'une collision avec un iceberg, lors de son voyage inaugural de Southampton à New York. **2 471 passagers** ont embarqué, et entre 1 490 et 1 520 personnes sont décédées lors de cette traversée.

Depuis plus de 100 ans, de nombreuses recherches ont été menées pour reconstituer les registres du navire. Nous disposons aujourd'hui d'un jeu de données (`titanic-full.csv`, disponible sur les jeux de données publics Kaggle / OpenML *Titanic3*) recensant plus de 1 300 passagers avec leurs numéros de billets, classes, cabines, origines, destinations et statuts de survie.

## Bases de données (tirage au sort)

Chaque groupe se voit attribuer par tirage au sort l'un des SGBD suivants :

- **PostgreSQL** (Relationnel)
- **MongoDB** (Document)
- **Elasticsearch** (Full-Text & Analytique)
- **Neo4j** (Graphes)

## Instructions

{{< callout type="warning" title="À lire attentivement" >}}
**Avant de réaliser quoi que ce soit**, il est **fortement recommandé** de lire le sujet **en entier** pour comprendre toutes les subtilités du jeu de données.
{{< /callout >}}

Commencez par analyser les données et leur structure : il sera probablement nécessaire de nettoyer ou transformer certaines colonnes via un script avant l'insertion.

### 1. Modélisation et ingestion

À partir des données fournies (`titanic-full.csv`), proposez une structure de données adaptée à votre SGBD et préparez un script permettant d'insérer l'ensemble des données.

{{< callout type="tip" title="Indice" >}}
Il y a des notions de **passagers** et de **tickets** qui sont deux entités distinctes (plusieurs passagers peuvent partager un même ticket, et le prix `fare` est associé au ticket).
{{< /callout >}}

### 2. Requêtes à fournir

Fournissez les requêtes permettant de répondre aux 15 questions suivantes :

1. Donner le nombre total de passagers présents dans le fichier.
2. Donner le nombre de décès et combien de corps ont été retrouvés.
3. Donner la classe qui a le meilleur taux de survie.
4. Donner le nombre de personnes qui ne sont pas concernées par la règle *« les femmes et les enfants d'abord »*.
5. Cette règle a-t-elle réellement été appliquée ? Justifiez par les chiffres.
6. Combien de personnes voyageaient en direction de **Washington DC** ?
7. Pour chaque ticket, combien de cabines ont été attribuées ? Lister tous les tickets et leurs cabines.
8. Donner l'âge moyen des femmes à bord du bateau.
9. Donner le prix moyen (`fare`) d'une place. *(Attention au lien entre ticket et passagers !)*
10. Pour chaque ticket, donner le nom de famille associé au ticket.
11. Quel est le prix moyen du trajet entre chaque étape (Southampton → Cherbourg → Queenstown → New York) ?
12. Lister les passagers qui voyageaient ensemble (même ticket / famille) et qui ont été séparés dans plusieurs canots de sauvetage.
13. Lister tous les pays d'origine des passagers ainsi que le nombre de passagers par pays.
14. Lister toutes les villes américaines de destination.
15. Existe-t-il des villes de destination qui sont également des villes d'origine ?

## Livrables et évaluation

- **Code (`/20`)** :
  - Dépôt Git contenant le projet, les scripts d'ingestion et les requêtes.
  - Les réponses aux 15 questions documentées.
  - Un fichier `README.md` clair expliquant comment lancer et reproduire le projet.
- **Présentation orale (`/20`, 10–15 minutes + questions)** :
  - Présentation de la modélisation et des commandes/scripts d'ingestion.
  - Démonstration des requêtes et des résultats obtenus.
  - Retour d'expérience sur l'utilisation du SGBD attribué (avantages et inconvénients).
