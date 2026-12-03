---
title: "Docker & Conteneurisation"
subtitle: "Conteneurs LXC/Docker, création d'images (Dockerfile, multi-stage) et orchestration avec Docker Compose"
courseRoot: true
toc: false
hideSectionListing: true
---

Ce module couvre la découverte de la conteneurisation (**LXC**, **cgroups**, **Docker**), la manipulation d'images et de conteneurs, la création d'images personnalisées avec `Dockerfile` (y compris *multi-stage*) et l'orchestration multi-conteneurs avec **Docker Compose** (ainsi qu'une ouverture vers **Docker Swarm** et **Kubernetes**).

## Objectifs du module

### 1. Découvrir le concept de Conteneur

- Présentation du concept **LXC** (Linux Containers) et des **cgroups**
- Présentation du concept de **Docker**
- Présentation de l'écosystème (Docker Hub, OCI, conteneurs vs machines virtuelles)

### 2. Savoir Créer et Manipuler des conteneurs

- Manipuler des images Docker :
  - Récupérer une image existante
  - Envoyer l'image de son application sur le Docker Hub
- Conteneuriser une application :
  - Créer une image (`Dockerfile`)
  - Créer une image *multi-stage*
- Gérer le système de fichiers Docker (couches, volumes, *bind mounts*)

### 3. Savoir Orchestrer des conteneurs

- Découvrir **Docker Compose**
- Mettre en place une stack applicative complète
- Configurer un réseau Docker :
  - Mettre en place des réseaux sécurisés et cloisonnés
  - Exposer un conteneur vers l'extérieur (reverse-proxy Traefik)

## Déroulé pédagogique

| Séance | Objectifs pédagogiques | Contenus associés |
|---|---|---|
| **Séance 1** | Présentation du concept LXC/Docker et de l'écosystème des conteneurs | [Présentation du module](/courses/fr-docker/1-presentation/) · [Activité 1 — Définition des termes](/courses/fr-docker/exercices/1-definitions/) · [Images et Containers](/courses/fr-docker/2-images-et-containers/) · [Activité 2 — Lancer des applications Docker](/courses/fr-docker/exercices/2-lancer-applications/) · [Évaluation — Cheatsheet Docker](/courses/fr-docker/evaluations/1-cheatsheet/) |
| **Séance 2** | Conteneuriser une application | [Docker — Dockerfile](/courses/fr-docker/3-dockerfile/) · [Activité 3 — Création d'image](/courses/fr-docker/exercices/3-creation-image/) |
| **Séance 3** | Orchestration | [Orchestration de conteneurs](/courses/fr-docker/4-orchestration/) · [Activité 4 — Docker-compose](/courses/fr-docker/exercices/4-docker-compose/) · [Évaluation — Application fullstack](/courses/fr-docker/evaluations/2-application-fullstack/) |

## Supports de cours

| # | Chapitre | Web |
|---|---|---|
| 1 | Docker — Présentation du module | [Lire](/courses/fr-docker/1-presentation/) |
| 2 | Images et Containers | [Lire](/courses/fr-docker/2-images-et-containers/) |
| 3 | Docker — Dockerfile | [Lire](/courses/fr-docker/3-dockerfile/) |
| 4 | Orchestration de conteneurs | [Lire](/courses/fr-docker/4-orchestration/) |

## Activités pratiques

| # | Activité | Web |
|---|---|---|
| 1 | Activité 1 — Définition des termes | [Ouvrir](/courses/fr-docker/exercices/1-definitions/) |
| 2 | Activité 2 — Lancer des applications Docker | [Ouvrir](/courses/fr-docker/exercices/2-lancer-applications/) |
| 3 | Activité 3 — Création d'image | [Ouvrir](/courses/fr-docker/exercices/3-creation-image/) |
| 4 | Activité 4 — Docker-compose | [Ouvrir](/courses/fr-docker/exercices/4-docker-compose/) |

## Évaluations

| # | Évaluation | Format | Web |
|---|---|---|---|
| 1 | Cheatsheet Docker | Individuel (PDF A4, 1 à 2 pages) | [Ouvrir](/courses/fr-docker/evaluations/1-cheatsheet/) |
| 2 | Application fullstack (Linker) | En groupe de 2 ou 3 | [Ouvrir](/courses/fr-docker/evaluations/2-application-fullstack/) |

## Documentation & Ressources

- [Règles pour me contacter](/about/contact/)
- [Travail de groupe, évaluation et gestion des conflits](/about/teamwork/)
- [Guide Traefik — Reverse Proxy pour Docker](/guide/traefik_fr/)
- [Docker Engine — Documentation officielle d'installation](https://docs.docker.com/engine/install/)
- [What is Docker? — IBM Cloud Learn](https://www.ibm.com/cloud/learn/docker)
- [Docker Compose for absolute beginners](https://towardsdatascience.com/docker-compose-for-absolute-beginners-how-does-it-work-and-how-to-use-it-examples-733ca24c5e6c)
- [Containers as Cookies: How to Use Containers](http://kaslin.rocks/container-cookies/)
- [Archive — Ancien cours Docker](/courses/archives/docker-old/)
