---
title: "Évaluation"
type: "3_evaluation"
level: 1
weight: 50
toc: true
---

L'objectif de ce projet est la mise en pratique des différents acquis de la formation Symfony au travers d'un projet d'équipe qui permettra de manipuler les différents concepts.

## Modalité de réalisation

Projet à réaliser en équipe de 3 personnes maximum.

(voir [Travail de groupe, évaluation et gestion des conflits](/about/teamwork/))

## Contraintes du projet

- Avoir un projet qui a un minimum de 4 entités (et pas besoin de plus de 8 entités)
- Avoir une relation de hiérarchie dans une entité avec elle-même *(par exemple : un utilisateur a un supérieur hiérarchique, et ce supérieur hiérarchique peut avoir un supérieur également...)*
- Ne pas utiliser Api Platform
- Proposer une fonctionnalité innovante : Ce point sera utilisé pour répondre à la question suivante :

{{< callout type="important" >}}
Pourquoi cette plateforme et pas X (X - insérer le nom d'un concurrent déjà existant)
{{< /callout >}}

## Modalité d'évaluation

**Une** note collective sera fournie. La note pourra être revue en fonction de l'implication de chacun, mais **uniquement** sur demande des étudiants du groupe.
voir [Travail de groupe, évaluation et gestion des conflits](/about/teamwork/)

# Critères d'évaluation du projet (/20 + Bonus /2)

| Critère | Barème |
|---|---|
| Qualité de la documentation | /3 |
| Fonctionnalités | /8 |
| Qualité du code & architecture | /6 |
| Gestion de projet | /3 |
| **Total** | **/20** |
| Déploiement (Bonus) | +2 |

### 1. Qualité de la documentation (/3)

- Un **README.md** propre, et utile, avec les informations indispensables du projet : ce README devra être rédigé en **Markdown**.
- Explication de la fonctionnalité innovante : *En quoi est-ce innovant ?*

### 2. Fonctionnalités (/8)

- CRUD sur les entités **sans EasyAdmin**
- Gestion de la relation de hiérarchie (ex : `Category` peut contenir une `Category` parente)
- Sécurité et authentification
- Fonctionnalité innovante pertinente et fonctionnelle

### 3. Qualité du code & architecture (/6)

- Qualité et lisibilité du code
- Respect des bonnes pratiques du framework Symfony
- Séparation claire des responsabilités *(architecture Request/Response de Symfony : Contrôleurs, Services, Entités/Repositories Doctrine, Vues Twig)*
- Respect du principe de Services

### 4. Gestion de projet (/3)

{{< columns >}}
{{< column width="67%" >}}
- Répartition des tâches (implication de chaque membre)
- Qualité des messages de commit (donc pas de titi/toto/tata)
{{< /column >}}

{{< column width="33%" >}}
<details>
<summary>please don't.</summary>

![Untitled](images/bad-git.png)
</details>
{{< /column >}}

{{< /columns >}}

### Déploiement (Bonus /2)

- Mise en ligne du site et déploiement. Le site doit être accessible depuis l'extérieur
- Le site est sécurisé en HTTPS

# Rendu

Le rendu se fera via **git**, sur la plateforme [GitHub](https://github.com/). L'utilisateur **decima** devra être invité dans chacun de vos projets pour permettre l'accès aux différents rendus et historique de travail du projet. Aucun travail ne sera évalué en dehors de la plateforme git et de la plateforme testée en ligne.

Date limite de rendu : **communiquée en cours** *(voir le calendrier de la formation)*.

**Tous les commits après cette date ne seront pas pris en compte lors de l’évaluation du code**

_Il existe un projet un peu plus dur si vous souhaitez aller plus loin_
