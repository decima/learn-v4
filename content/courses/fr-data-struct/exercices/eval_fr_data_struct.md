---
title: "Évaluation - Aventure textuelle"
type: "3_evaluation"
level: 1
weight: 10
slides: false
---

Dans le cadre du module **Structures de données**, l'évaluation porte sur la conception de structures de données adaptées et la manipulation de plusieurs formats de données.

Créez une aventure textuelle jouable en **ligne de commande**, dans **le langage de votre choix**, inspirée des « livres dont vous êtes le héros » (exemples sur [bibl.remz.ca](https://bibl.remz.ca/)).

## Modalités de rendu

- **Équipe** : par **binôme** (ou en **trinôme** si effectif impair, sauf si classe de 3 étudiants dans ce cas **en solo**) — voir [les règles de travail en équipe](/about/teamwork/).
- **Durée** : ~1 mois (date de rendu communiquée par l'intervenant).
- **Rendu** : via un dépôt **GitHub** (invitez **`Decima`** au projet) avec un historique Git régulier et représentatif du travail de chacun.
- En cas de question : voir [les règles pour me contacter](/about/contact/).

---

## Cahier des charges

### 1. Scénario en JSON & séparation moteur / données

- Vous êtes **libres** de concevoir l'histoire et la structure de vos fichiers de données.
- L'intégralité de l'aventure doit être définie dans un fichier **JSON** : aucun texte d'histoire ni aucune scène ne doit être codé en dur dans le programme.
- Votre aventure doit proposer de vrais choix : **embranchements**, **chemins qui se rejoignent**, **retours en arrière possibles** et **plusieurs fins** (au moins une victoire et une défaite).
- Le gameplay doit intégrer :
  - les **caractéristiques / compétences** du personnage,
  - le concept de **lancer de dés** (lié aux actions ou statistiques du joueur).

Exemple de déroulement en ligne de commande :

```text
Vous êtes devant l'entrée de la grotte, et vous entendez un bruit au loin.

1. Je rentre dans la grotte
2. Je retourne travailler mon projet.

Votre choix ? <- 1

Finalement vous vous dites qu'entrer dans une mine c'est moins dangereux que
satisfaire un professeur sadique.

Soudain, un troll vous attaque !

1. Essayer de se défendre (lancer un dé) ?
2. Fuir ?

Votre choix ? <- 1

Vous avez fait <- 6 !
```

### 2. Validation du fichier JSON

Votre programme doit intégrer une **validation du scénario JSON** (au chargement et/ou via une option dédiée, ex. `--validate`) capable de détecter et signaler clairement :

- une syntaxe JSON invalide ou des champs obligatoires manquants,
- un choix pointant vers une étape inexistante,
- des étapes inaccessibles depuis le point de départ,
- l'absence de fin atteignable (ou une impasse sans issue).

Pour prouver le bon fonctionnement de cette validation, vous devez fournir dans votre dépôt **au moins 3 fichiers JSON volontairement invalides** (par exemple dans un dossier `examples/invalid/` ou `tests/`) couvrant différents cas d'erreur, accompagnés de la commande permettant de les tester.

### 3. Personnage, sauvegarde et reprise en XML

Au lancement du programme, le joueur doit pouvoir :

1. **Démarrer une nouvelle partie** en définissant son personnage (nom, statistiques, compétences…), **ou**
2. **Reprendre une partie en cours** à partir d'un fichier de sauvegarde existant.

La sauvegarde doit être stockée au format **XML** (par exemple `save.xml` ou `game.xml`, encodé en UTF-8 avec `<?xml version="1.0" encoding="UTF-8"?>`). Elle se déclenche **automatiquement à chaque étape** et/ou via une **commande explicite** (ex. `save` / `quit`). Ce fichier **doit contenir** :

- les informations, statistiques et compétences du personnage,
- sa progression actuelle (étape en cours),
- **l'historique complet du parcours effectué jusque-là** (étapes visitées, choix réalisés, jets de dés…), indispensable pour pouvoir générer le compte rendu complet même après avoir quitté et repris la partie.

### 4. Génération du compte rendu final (Markdown, HTML, JPEG & SVG)

Quand la partie s'achève (victoire ou défaite), le programme génère automatiquement le récit complet de l'aventure parcourue, sous **deux formats obligatoires** :

- un fichier **Markdown** (`.md`),
- une version **HTML** (`.html`) sémantique et valide (`<meta charset="utf-8">`), directement consultable dans un navigateur *(la mise en page peut rester sobre : le CSS n'est pas évalué)*.

Ce compte rendu illustré doit intégrer **deux formats d'images** :

- des images **JPEG** (`.jpg` / `.jpeg`) locales, fournies dans le dépôt et référencées dans le scénario pour illustrer les lieux ou événements rencontrés,
- au moins une image **SVG** (`.svg`) **générée dynamiquement par votre programme** à la fin de la partie et intégrée dans le Markdown et le HTML (par exemple : une représentation visuelle du parcours effectué, une fiche/jauge finale des statistiques du personnage, etc.).

Veillez à utiliser des **chemins relatifs** partout (chargement des fichiers, liens vers les JPEG et le SVG) et à gérer proprement l'encodage **UTF-8** (accents et caractères spéciaux) sur l'ensemble des formats.

### Bonus (optionnel)

- Ajouter une gestion d'**inventaire** s'appuyant sur un **catalogue d'objets au format YAML** (par exemple `items.yaml`), sauvegardé dans le XML du personnage et contrôlé par le validateur du scénario.

{{< callout type="caution" >}}
**README & usage de l'IA**

- Fournissez un `README.md` complet : prérequis, installation, lancement d'une partie, commande pour tester la validation sur vos **3 JSON invalides**, et une courte section expliquant vos **choix de structure** (JSON et XML).
- Consultez les règles sur [l'IA et l'enseignement](/about/ai-and-teaching/) : **vous devez maîtriser chaque ligne rendue**. Tout code sur-ingénieré (abstractions inutiles, fichiers/fonctions morts, commentaires génériques ou incohérences avec le `README.md`) sera pénalisé.
{{< /callout >}}

---

## Fonctionnalités attendues

- Créer un personnage et jouer au jeu en ligne de commande (avec gestion des erreurs de saisie)
- Sauvegarder la progression complète en **XML** et pouvoir **reprendre** une partie interrompue
- Valider un scénario **JSON** (prouvé avec 3 fichiers JSON invalides)
- Générer le compte rendu final en **Markdown** et en **HTML**, illustré avec des **JPEG** et un **SVG généré dynamiquement**

## Barème indicatif

| Catégorie | Points | Critères évalués |
|---|---:|---|
| **Structures de données** | `/6` | Pertinence de la modélisation du scénario (embranchements, convergences, retours, séparation moteur/données) ; structure claire de la sauvegarde XML (personnage, progression et historique) ; justification des choix dans le README |
| **Formats** | `/5` | Respect strict des formats JSON, XML (lecture/écriture), Markdown, HTML sémantique valide, intégration d'images JPEG et génération d'un SVG valide (encodage UTF-8 propre) |
| **Algorithmique & Validation** | `/5` | Boucle CLI robuste (zéro crash), statistiques joueur et lancer de dé, sauvegarde/reprise complète, validation du JSON (démontrée avec 3 JSON invalides), génération complète MD + HTML + SVG |
| **Qualité** | `/4` | README complet (installation, usage, tests, choix de structure), historique Git incrémental et pertinent, code lisible et sobre (sans sur-ingénierie), qualité du contenu |
