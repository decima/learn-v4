---
title: "Évaluation 2 — Application fullstack (Linker)"
subtitle: "Conteneurisation multi-stage (dev & prod) et déploiement avec Traefik et réseaux cloisonnés"
type: "3_evaluation"
level: 3
weight: 60
---

L'évaluation porte sur la **conteneurisation optimisée** d'une application full-stack frontend et backend fournie, et son **déploiement**.

L'objectif est de proposer une ou plusieurs images Docker pour des environnements de **développement** et de **production**, accompagnées d'une documentation (`README.md`) permettant à n'importe qui de lancer le projet.

## Exercice

### Conteneurisation pour le développement et la production

L'application **Linker** est une application Symfony 6.2 et PHP 8.2 qui permet de stocker des liens dans des fichiers au format JSON :

- Dépôt GitHub : [github.com/decima/Linker](https://github.com/decima/Linker)

### Déploiement

- Pour le déploiement, chaque serveur est fourni avec un nom de domaine (ainsi que tous ses sous-domaines pointant vers la machine).
- L'objectif est de déployer les différents conteneurs à l'aide du reverse-proxy [Traefik](https://traefik.io/) (voir aussi le [Guide Traefik](/guide/traefik_fr/)).

## Modalités d'évaluation et de rendu

- Travail en **groupe de 2 ou 3** (voir [Travail de groupe, évaluation et gestion des conflits](/about/teamwork/))
- Créez un dépôt Git **privé** à partir du [projet template Linker](https://github.com/decima/Linker/generate) et partagez-le avec `@Decima`
- Un fichier `README.md` complet doit être fourni pour expliquer comment lancer le projet en développement et en production

## Barème /20

### Conteneurisation de l'application (/6)

- Utilisation du **multi-stage build**
- Un seul conteneur applicatif optimisé à la fin

### Déploiement de l'application (/10)

- Mise en place de **Traefik**
- **Cloisonnement** des différents conteneurs en réseaux Docker dédiés
- Mise en place de l'**HTTPS** *(bonus +1)*

### Rendu (/4)

- `README.md` de qualité couvrant :
  - Prérequis
  - Installation
  - Environnement de développement
  - Environnement de production
