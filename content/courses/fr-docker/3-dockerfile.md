---
title: "3 — Docker — Dockerfile"
subtitle: "Architecture des images, héritage, gestion des images, instructions Dockerfile, multi-stage et build"
type: "1_course"
level: 2
weight: 3
---

## Docker architecture

Après avoir travaillé avec les images et les conteneurs, on va s'intéresser aux images et à la création de nouvelles images.

Une image est le **build** d'un **Dockerfile**. Et c'est à partir de l'image qu'on lance un **container**.

On peut faire une analogie avec la programmation :

- un **Dockerfile**, c'est votre code source ;
- l'**image**, c'est le code compilé ;
- le **conteneur**, c'est le programme qui tourne.

{{< figure src="images/06_dockerfile_22.png" width="75%" align="center" >}}

---

## Image et héritage

Une image est **toujours** originaire d'une autre image ; la seule exception à cela est l'image **`scratch`**. C'est la même chose que l'héritage en programmation.

Prenons par exemple l'image de **Gradle:5.1**, un compilateur Java.

{{< callout type="warning" >}}
**N'utilisez pas `scratch`** — *sauf si chaque octet compte* — et dans ces cas, privilégiez les images **`alpine`** qui sont légères. L'image `alpine` offre a minima un shell, là où `scratch` ne contient **rien**.
{{< /callout >}}

{{< figure src="images/06_dockerfile_23.png" width="75%" align="center" caption="Chaîne d'héritage de Gradle:5.1" >}}

### Images communes

Voici une liste non exhaustive d'images qui pourraient vous être utiles dans vos projets :

- `ubuntu` : image de base d'un système d'exploitation
- `alpine` : image de base d'un système d'exploitation, *lightweight* (~4,41 Mo)
- `php` / `python` / `node`
- `mysql` / `postgresql` / `mongodb`
- `docker` (appelé aussi **DinD** — *Docker in Docker* — image qui contient Docker)

La recherche sur le Docker Hub permet de retrouver toutes les images : [hub.docker.com/search](https://hub.docker.com/search).

---

## Gestion des images

### `docker pull`

Permet de récupérer une image depuis le registry de son choix :

```bash
docker pull [OPTIONS] name[:tag]
```

{{< callout type="warning" title="Attention aux tags génériques" >}}
Si par exemple vous avez téléchargé `php:8` il y a 1 an, vous avez certainement récupéré **PHP 8.1**, là où si vous le faites maintenant, vous aurez certainement **PHP 8.2** ou plus. Pour éviter ces soucis, n'utilisez pas de tags trop génériques, ni le tag `latest` — sauf si vous savez ce que vous faites.

**Un tag peut être RÉÉCRIT.**
{{< /callout >}}

### `docker images`

Permet de lister toutes les images présentes sur votre machine. Pensez à utiliser `--no-trunc` pour avoir l'identifiant complet de l'image.

### `docker image tag`

Vous pouvez tagger une image existante (qu'elle soit la vôtre ou non) et ainsi conserver sur votre machine le tag de votre choix.

`docker image tag php:7 myphp:1` va donner par exemple :

```bash
REPOSITORY   TAG  IMAGE ID      CREATED     SIZE
myphp        1    41d814f0c01c  6 days ago  367MB
php          7    41d814f0c01c  6 days ago  367MB
```

### `docker login`

Pour utiliser le registry par défaut (`hub.docker.com`) ou un autre registry, il faut d'abord s'y connecter :

```bash
docker login [REGISTRY_ADDRESS|docker.io]
```

### `docker push`

Si vous avez les bonnes permissions, vous pouvez envoyer votre image Docker sur le registry :

```bash
docker push IMAGE[:TAG]
```

---

## Dockerfile

{{< callout type="note" >}}
Le **Dockerfile** est la déclaration utilisée pour construire une image.
{{< /callout >}}

Chaque ligne d'un fichier `Dockerfile` est une étape dans le build d'une image et cette étape peut être **mise en cache**.

```dockerfile
FROM golang:1.19-alpine AS backend
RUN mkdir /app
COPY go.mod /app
COPY go.sum /app
WORKDIR /app
RUN go mod download
COPY . /app
RUN CGO_ENABLED=0 go build -o activity2 .

FROM alpine
RUN mkdir -p /app
WORKDIR /app
COPY --from=backend /app/activity2 ./activity2
RUN chmod a+x activity2
EXPOSE 9000
ENTRYPOINT /app/activity2
```

Passons en revue les instructions les plus communes d'un `Dockerfile` :

---

### `FROM`

Comme vu précédemment, une image est toujours à l'origine d'une autre image. L'instruction `FROM` permet de définir l'image de base.

Par exemple, si on souhaite utiliser Nginx comme image de base :

```dockerfile
FROM nginx:1.23
```

#### Multi-stage builds

Un **build multi-stage** est un build en plusieurs étapes où chaque étape utilise une image d'origine différente. On peut donc définir plusieurs `FROM` et les nommer avec la forme `FROM image AS stageName`.

Par exemple, dans le cas d'un projet frontend, on va vouloir Node.js pour la partie compilation et un Nginx pour servir les fichiers statiques :

```dockerfile
FROM node:gallium-alpine AS compilingStep

# instructions de compilation

FROM nginx:1.23 AS runtimeStep

# instructions d'exécution
```

---

### `LABEL`

`LABEL` est utilisé pour ajouter des métadonnées textuelles, par exemple le nom du mainteneur ou une description.

```dockerfile
LABEL <key>=<value> [<key2>=<value2>...]
```

Exemple :

```dockerfile
LABEL maintainer="Henri"
LABEL version="1.0" api.version="1.5"
LABEL version="1.0" \
      api.version="1.5"
LABEL description="some description \
in multilines"
```

Pour récupérer les informations de l'image, il est possible de l'inspecter :

```bash
docker image inspect NAME
```

---

### `WORKDIR`

L'instruction `WORKDIR` permet de changer le dossier de travail courant. Le dernier `WORKDIR` déclaré sera également le dossier courant dans lequel votre conteneur démarrera.

```dockerfile
FROM node:gallium-alpine AS compilingStep
WORKDIR /app

FROM nginx:1.23 AS runtimeStep
WORKDIR /var/www/html
```

---

### `COPY`

`COPY` permet de copier le contenu de la machine dans le conteneur, ou entre plusieurs stages.

- Avec `--from=<stage>`, on peut spécifier le stage d'origine.
- Avec `--chown=<user>:<group>`, on peut changer le propriétaire du fichier.

```dockerfile
FROM node:gallium-alpine AS compilingStep
COPY . /app
WORKDIR /app

FROM nginx:1.23 AS runtimeStep
WORKDIR /var/www/html
COPY --from=compilingStep /app/dist .
```

---

### `ADD`

`ADD`, comme `COPY`, permet de copier un fichier **uniquement** de l'extérieur d'un conteneur dans le stage courant (il ne permet pas de copier entre 2 stages).

`ADD` offre néanmoins 2 fonctionnalités supplémentaires :

- Si on lui passe **un lien (URL)**, il va **télécharger** le fichier avant de le copier.
- Si on lui passe une **archive `.tar`**, il va la **décompresser** directement dans le conteneur dès qu'il l'a copiée.

{{< callout type="warning" >}}
**Attention**, `ADD` ne fait pas les deux en même temps (une archive téléchargée via URL n'est pas décompressée automatiquement).
{{< /callout >}}

```dockerfile
FROM node:gallium-alpine AS compilingStep
WORKDIR /app
COPY ./ .
ADD https://loremflickr.com/320/240 ./static/

FROM nginx:1.23 AS runtimeStep
WORKDIR /var/www/html
COPY --from=compilingStep /app/dist /var/www/html
```

---

### `RUN`

L'instruction `RUN` permet de lancer l'exécution de commandes **à la création de l'image**. C'est grâce à elle qu'on va installer des dépendances, compiler du code, etc.

{{< callout type="tip" title="Conseil d'optimisation !" >}}
Chaque ligne d'instruction du `Dockerfile` **est mise en cache** à chaque création d'image : pensez donc à organiser vos lignes en commençant par **ce qui change le moins** puis par **ce qui change le plus**.
{{< /callout >}}

```dockerfile
# Compiling Stage
FROM node:gallium-alpine AS compilingStep

WORKDIR /app
COPY ./package.json yarn.lock .

# Installation of dependencies (cached unless package.json/yarn.lock changes)
RUN npm install -g yarn && yarn

COPY ./src ./src
ADD https://loremflickr.com/320/240 ./static/

# Building the project
RUN yarn build
```

---

### `ENV`

L'instruction `ENV` permet de définir des variables d'environnement. Elle n'empêche pas la valeur d'être surchargée à l'exécution, mais elle garantit une valeur par défaut et la rend disponible **pendant la création de l'image** comme au runtime.

```dockerfile
ENV APP_STORAGE="/data"
```

---

### `VOLUME`

L'instruction `VOLUME` permet de déclarer des points de montage de volumes. Si vous ne spécifiez pas de volume à la création du conteneur, Docker créera un volume anonyme. Dans le conteneur, le dossier est créé s'il n'existe pas.

```dockerfile
VOLUME ["/var/www/html/upload"]
```

---

### `EXPOSE`

L'instruction `EXPOSE` permet de déclarer à Docker quel port le conteneur écoute au runtime.

Cette instruction **ne publie pas** le port à proprement parler : il s'agit surtout de documentation.

```dockerfile
EXPOSE 80/tcp
EXPOSE 80/udp
```

Pour publier le port, il faudra spécifier `-p portExterne:portDéclaré` (ports spécifiques) ou `-P` (assignation automatique).

---

### `ENTRYPOINT`

L'instruction `ENTRYPOINT` permet de définir le script / binaire exécuté au lancement du conteneur.

Il existe plusieurs syntaxes, mais **la seconde (forme *exec* JSON)** est recommandée pour qu'elle soit compatible avec `CMD` :

```dockerfile
# Forme shell
ENTRYPOINT node index.js

# Forme exec (recommandée)
ENTRYPOINT ["node", "index.js"]
```

---

### `CMD`

Comme `ENTRYPOINT`, `CMD` permet de définir la commande par défaut au lancement du conteneur. Elle a trois formes :

- `CMD ["executable", "param1", "param2"]` pour lancer un exécutable ;
- `CMD ["param1", "param2"]` comme paramètres par défaut de l'`ENTRYPOINT` ;
- `CMD command param1 param2` pour lancer depuis un shell.

---

### `CMD` et `ENTRYPOINT`

`CMD` et `ENTRYPOINT` définissent quelle commande est exécutée dans le conteneur. Il est **obligatoire** d'en définir a minima un des deux (ou d'en hériter de l'image parente).

Si les deux sont précisés :

| | Pas de `ENTRYPOINT` | `ENTRYPOINT A B` | `ENTRYPOINT ["A", "B"]` |
|---|---|---|---|
| **Pas de `CMD`** | *Erreur* | `/bin/sh -c A B` | `A B` |
| **`CMD ["C", "D"]`** | `C D` | `/bin/sh -c A B` | `A B C D` |
| **`CMD C D`** | `/bin/sh -c C D` | `/bin/sh -c A B` | `A B /bin/sh -c C D` |

---

### `USER`

`USER` permet de changer d'utilisateur dans le conteneur. Le changement d'utilisateur est effectif pour toutes les instructions `RUN`, `CMD` et `ENTRYPOINT` suivantes.

{{< callout type="warning" title="Sécurité" >}}
L'utilisateur **`root`** (`uid: 0`) est l'utilisateur par **défaut**. Néanmoins, il **n'est pas recommandé** d'exécuter un conteneur en `root` pour des raisons de sécurité.
{{< /callout >}}

```dockerfile
USER <user>[:<group>]
USER <UID>[:<GID>]
```

```dockerfile
FROM ubuntu

RUN adduser bob

RUN id
# outputs root

USER bob
RUN id
# outputs bob

USER root
RUN id
# outputs root

CMD id
# outputs root
```

---

### `ARG`

L'instruction `ARG` permet de définir quelles variables peuvent être passées **au moment du build** (`--build-arg`). Si on passe des arguments au build qui ne sont pas déclarés, le build échouera (ou émettra un avertissement).

```dockerfile
ARG <name>[=<default value>]
```

---

## Build

Avant de pouvoir utiliser l'image Docker pour créer des conteneurs, il faut la construire :

```bash
docker build /path/to/folder
```

La pratique la plus courante est de construire l'image directement dans le dossier courant : `docker build .`.

Pour tagger l'image au build :

```bash
docker build -t [REGISTRY/][COMPANY/]IMAGE[:tag] \
             [-t [REGISTRY2/][COMPANY2/]IMAGE2[:tag]] \
             .
```

Par exemple :

```bash
docker build -t registry.h91.co/projets/demo:1 .
```

> **Mise en pratique** : [Activité 3 — Création d'image](/courses/fr-docker/exercices/3-creation-image/)
