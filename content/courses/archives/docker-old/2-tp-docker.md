---
title: "TP 1 — Premiers pas avec Docker"
subtitle: "Concepts fondamentaux, manipulation d'images, conteneurs, ports et volumes"
type: "2_exercise"
level: 1
weight: 2
---

L'objectif de cette séance est de vous faire découvrir **Docker** et ses commandes essentielles afin de préparer le déploiement conteneurisé d'une application web.

{{< callout type="note" >}}
Les encadrés **Questions** tout au long du TP contiennent des questions de compréhension auxquelles vous devez répondre dans vos notes / votre cheatsheet.
{{< /callout >}}

## 1. Concepts fondamentaux

Avant de lancer votre premier conteneur, définissez les concepts suivants :

1. **LXC**, c'est quoi ?
2. **Docker**, c'est quoi ?
3. Qu'est-ce qu'un **conteneur** ? En quoi diffère-t-il d'une machine virtuelle ?
4. Quelle est la différence entre une **Image** et un **Conteneur** ?

## 2. Hello Container

Pour la première étape, nous allons lancer un conteneur qui affiche *Hello World* :

```bash
docker run hello-world
```

Si tout se passe bien, Docker affiche une sortie semblable à :

```text
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
1b930d010525: Pull complete
Digest: sha256:f9dfddf63636d84ef479d645ab5885156ae030f611a56f3a7ac7f2fdd86d7e4e
Status: Downloaded newer image for hello-world:latest

Hello from Docker!
This message shows that your installation appears to be working correctly.
```

Plusieurs étapes importantes apparaissent dans cette sortie :

- `Unable to find image 'hello-world:latest' locally` : Docker n'a pas trouvé l'image en local et la télécharge depuis le Docker Hub.

{{< callout type="tip" title="Questions" >}}
1. À quoi correspond le `:latest` dans le nom de l'image ?
2. Qu'est-ce qu'un **Digest** (`sha256:...`) ?
{{< /callout >}}

Pour voir les conteneurs actuellement en cours d'exécution :

```bash
docker ps
# alias de :
docker container ls
```

{{< callout type="tip" title="Question" >}}
Pourquoi ne voit-on pas notre conteneur `hello-world` dans `docker ps` ?
{{< /callout >}}

Pour afficher **tous** les conteneurs (y compris arrêtés) :

```bash
docker ps -a
```

```text
CONTAINER ID   IMAGE         COMMAND    CREATED         STATUS                     PORTS   NAMES
40c279dd8e71   hello-world   "/hello"   9 minutes ago   Exited (0) 9 minutes ago           keen_chaplygin
```

Colonnes affichées :

- `CONTAINER ID` : identifiant unique du conteneur
- `IMAGE` : image utilisée
- `COMMAND` : commande exécutée au démarrage du conteneur
- `CREATED` : date de création
- `STATUS` : état courant (actif ou arrêté avec son code retour)
- `PORTS` : ports exposés/mappés
- `NAMES` : nom du conteneur (généré aléatoirement par défaut)

Lançons maintenant un conteneur en lui attribuant un nom explicite :

```bash
docker run --name hello hello-world
```

{{< callout type="tip" title="Question" >}}
Que se passe-t-il si vous essayez de réexécuter exactement la même commande `docker run --name hello hello-world` une seconde fois ? Pourquoi ?
{{< /callout >}}

## 3. Hello Nginx

### Télécharger une image (`pull`)

Pour la suite de ce TP, téléchargeons l'image officielle **Nginx** :

```bash
docker pull nginx:alpine
```

Pour lister les images présentes en local :

```bash
docker images
# alias de :
docker image ls
```

```text
REPOSITORY    TAG      IMAGE ID       CREATED       SIZE
nginx         alpine   ed21b7a8aee9   2 weeks ago   42MB
hello-world   latest   fce289e99eb9   1 year ago    13kB
```

### Lancer un conteneur Nginx en arrière-plan

```bash
docker run -d --name mysite nginx:alpine
```

Un nouvel argument a été ajouté : `-d` (mode **détaché**).

{{< callout type="tip" title="Question" >}}
Qu'est-ce que le mode détaché (`-d`) ?
{{< /callout >}}

En exécutant `docker ps`, on constate que le conteneur tourne :

```text
CONTAINER ID   IMAGE          COMMAND                  CREATED         STATUS         PORTS    NAMES
1fe32a24c152   nginx:alpine   "/docker-entrypoint.…"   3 seconds ago   Up 2 seconds   80/tcp   mysite
```

Arrêtons puis supprimons ce conteneur :

```bash
docker stop mysite
docker rm mysite
```

Pour supprimer automatiquement un conteneur dès son arrêt, utilisez l'option `--rm` :

```bash
docker run --rm -d --name mysite nginx:alpine
```

### Accéder au conteneur via son adresse IP (Linux)

{{< callout type="note" >}}
Sous macOS et Windows (Docker Desktop), l'IP interne du bridge Docker n'est pas routable directement depuis l'hôte : passez directement à la section suivante (*Exposition de ports*).
{{< /callout >}}

Pour inspecter les métadonnées d'un conteneur :

```bash
docker container inspect mysite
```

{{< callout type="tip" title="Question" >}}
Quelles catégories d'informations sont renvoyées par `docker inspect` ?
{{< /callout >}}

Pour extraire directement son adresse IP interne :

```bash
docker inspect mysite -f "{{.NetworkSettings.Networks.bridge.IPAddress}}"
```

En ouvrant cette adresse IP dans votre navigateur sous Linux, vous verrez la page par défaut **Welcome to nginx!**. C'est la seule fois dans ce TP que vous accéderez directement à l'IP interne d'un conteneur.

### Exposer un port sur l'hôte (`-P` et `-p`)

Arrêtez le conteneur précédent (`docker stop mysite`), puis relancez-le avec l'option `-P` (majuscule) :

```bash
docker run --rm -d -P --name mysite nginx:alpine
docker ps
```

```text
CONTAINER ID   IMAGE          COMMAND                  CREATED         STATUS         PORTS                     NAMES
10b5fc5ddefe   nginx:alpine   "/docker-entrypoint.…"   3 seconds ago   Up 2 seconds   0.0.0.0:32769->80/tcp     mysite
```

Docker a attribué automatiquement un port libre sur l'hôte (ici `32769`) redirigé vers le port `80` du conteneur. La page Nginx est accessible sur `http://localhost:32769`.

Arrêtez de nouveau le conteneur et choisissez maintenant un port fixe (`8081`) avec `-p 8081:80` :

```bash
docker run --rm -d -p 8081:80 --name mysite nginx:alpine
```

Ouvrez `http://localhost:8081` dans votre navigateur.

{{< callout type="tip" title="Question" >}}
Quelle est la différence entre `-P` et `-p <port_hote>:<port_conteneur>` ?
{{< /callout >}}

## 4. Déployer une page HTML personnalisée (Volumes / Bind Mounts)

Créez un sous-dossier `site` contenant une page `index.html` :

```bash
mkdir -p "$PWD/site" && echo '<h1>Hello World depuis Docker !</h1>' > "$PWD/site/index.html"
```

{{< callout type="note" title="Astuce" >}}
`$PWD` est la variable d'environnement contenant le chemin absolu du répertoire courant (vérifiez avec `echo "$PWD"`).
{{< /callout >}}

Arrêtez le conteneur `mysite` précédent puis relancez-le en montant votre dossier local `site` dans `/usr/share/nginx/html/` à l'intérieur du conteneur :

```bash
docker stop mysite
docker run --rm -d -p 8081:80 -v "$PWD/site:/usr/share/nginx/html" --name mysite nginx:alpine
```

Rechargez `http://localhost:8081` : votre page personnalisée s'affiche immédiatement, et toute modification locale du fichier `site/index.html` est répercutée en temps réel !
