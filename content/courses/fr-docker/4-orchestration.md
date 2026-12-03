---
title: "4 — Orchestration de conteneurs"
subtitle: "Docker Compose (services, networks, volumes), Docker Swarm et Kubernetes"
type: "1_course"
level: 3
weight: 4
---

Dans cette partie du cours, on va parler d'orchestrateurs. Tous les orchestrateurs ne seront pas traités en profondeur, mais seront quand même présentés.

## Récap' de ce qui a été vu avant

- Les images Docker, comment en créer et comment les utiliser.
- Comment créer des volumes, définir des variables d'environnement, des réseaux et attacher tout cela à des conteneurs.

Dans cette partie, on va parler d'orchestration simple avec **Docker Compose**, et nous aborderons quelques notions de **Docker Swarm** et **Kubernetes**.

---

## Vous avez dit Orchestration ?

{{< callout type="note" title="Définition" >}}
*L'orchestration est la **science musicale** qui décrit les règles **de distribution** des différentes parties ou voix **à exécuter aux instruments** correspondants. Autrement dit, le compositeur en train d'« orchestrer » **distribue consciemment** sa musique aux instruments d'après le résultat sonore qu'il souhaite obtenir.*
{{< /callout >}}

Concrètement, l'orchestration consiste à **DISTRIBUER** et **ORGANISER** les conteneurs.

---

## Orchestration simple (`docker-compose`)

Pour orchestrer des conteneurs, on peut définir une configuration `docker-compose.yml` (ou `compose.yaml`) au format YAML. Cette syntaxe s'articule autour de plusieurs concepts déjà vus précédemment :

```yaml
version: ...
name: my-project
services: ...
networks: ...
volumes: ...
```

{{< figure src="images/08_orchestration_24.png" width="55%" align="center" >}}

---

### `version`

La clé `version` définit la version de la spécification du fichier, sa syntaxe, ses dépréciations, etc. (ex. `"3.8"`, désormais optionnelle avec Compose Specification v2).

```yaml
version: "3.8"
name: my-project
services: ...
networks: ...
volumes: ...
```

Référence : [docs.docker.com/compose/compose-file/compose-versioning](https://docs.docker.com/compose/compose-file/compose-versioning/).

---

### `services`

Les `services` contiennent toutes les informations pour construire un ou plusieurs conteneurs. Un service, c'est **un conteneur** à un **état souhaité** : le système va tout mettre en place pour essayer d'atteindre cet état. Chaque instruction définit les paramètres de création du conteneur et bien plus.

```yaml
version: "3.8"
name: my-project
services:
  my-app:
    container_name: container-name
    image: some-image:latest
    build:
      context: .
      args:
        ARG1: some-arg
    entrypoint: ./some_entrypoint
    command: some command
    ports:
      - "8000:5173"
    env_file:
      - ./file.env
    environment:
      ENV_1: env1
      ENV_2: env2
    volumes: [...]
    networks: [...]
networks: ...
volumes: ...
```

---

### `networks`

L'instruction **`networks`** permet de définir les réseaux à créer ou utiliser par le fichier `docker-compose` et qui seront accessibles par les services.

```yaml
version: "3.8"
name: my-project
services:
  serviceA:
    networks:
      - my-internal-network
      - external-network
      - truc
  serviceB:
    networks:
      - my-internal-network
networks:
  truc:
  my-internal-network: ~
  external-network:
    external: true
volumes: ...
```

---

### `volumes`

L'instruction **`volumes`** permet de définir les volumes à créer ou utiliser par le fichier `docker-compose` et qui seront accessibles par les services.

```yaml
version: "3.8"
name: my-project
services:
  app:
    volumes:
      - ./upload:/upload
  database:
    volumes:
      - data:/data
      - logs:/logs
volumes:
  data: ~
  logs:
    external: true
```

Il existe de nombreuses autres configurations possibles, toutes disponibles dans la documentation officielle : [docs.docker.com/compose/compose-file](https://docs.docker.com/compose/compose-file/).

> **Mise en pratique** : [Activité 4 — Docker-compose](/courses/fr-docker/exercices/4-docker-compose/)

---

## Docker Swarm

**Docker Swarm** est un orchestrateur plus complexe. Son objectif est de fournir la **simplicité** de Docker Compose tout en **répartissant la charge** sur plusieurs machines.

- On parle de **`node`** pour chaque machine, avec un ou plusieurs **`managers`** pour orchestrer.
- On parle alors de **`stack`** qui représente un ensemble de **`services`**.

{{< figure src="images/08_orchestration_25.png" width="80%" align="center" >}}

---

## Kubernetes

**Kubernetes** est la solution d'orchestration open-source la plus utilisée aujourd'hui, créée par Google en 2014. Elle équipe notamment les clouds d'AWS ([EKS](https://aws.amazon.com/eks/)), GCP ([GKE](https://cloud.google.com/kubernetes-engine)) et Azure ([AKS](https://azure.microsoft.com/en-us/products/kubernetes-service/#overview)).

Étant standardisée par rapport aux solutions précédentes, elle est nettement plus populaire que Docker Swarm.

{{< figure src="images/08_orchestration_26.png" width="80%" align="center" >}}

{{< figure src="images/08_orchestration_27.png" width="80%" align="center" >}}

En savoir plus sur la BD Kubernetes de Google Cloud : [cloud.google.com/kubernetes-engine/kubernetes-comic](https://cloud.google.com/kubernetes-engine/kubernetes-comic).
