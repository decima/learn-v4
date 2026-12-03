---
title: "Activité 2 — Lancer des applications Docker"
subtitle: "Installation, manipulation de conteneurs, images, volumes, ports, variables d'environnement et réseaux"
type: "2_exercise"
level: 1
weight: 20
---

Cette activité a pour objectif la manipulation d'images Docker et une prise en main de l'environnement.

## Légende

{{< callout type="note" title="Info" >}}
Les blocs **Info** sont là pour vous apporter des informations supplémentaires ou des pistes de recherche.
{{< /callout >}}

{{< callout type="important" title="Réflexion" >}}
Les blocs **Réflexion** sont là pour vous poser des questions auxquelles répondre durant le TP.
{{< /callout >}}

{{< callout type="warning" title="Attention" >}}
Les blocs **Attention** sont là pour vous indiquer qu'il y a une information ou une opération importante.
{{< /callout >}}

{{< callout type="tip" title="Validation" >}}
Les blocs **Validation** sont là pour vous faire valider votre progression.
{{< /callout >}}

---

## Installation de Docker 🔨

Pour commencer, il faut installer Docker sur votre machine (ou sur votre serveur en SSH). Pour cela, suivez [la documentation officielle d'installation sur Ubuntu](https://docs.docker.com/engine/install/ubuntu/).

Une fois installé, ajoutez l'utilisateur `student` (ou votre utilisateur courant) au groupe `docker` :

```bash
sudo usermod -a -G docker student
```

Puis relancez la connexion SSH (ou votre session).

### Premier Container

Lancez la commande suivante dans le terminal :

```bash
docker run hello-world
```

{{< callout type="important" title="Réflexion" >}}
- À quoi correspond la commande `docker run` ?
- À quoi correspond `hello-world` ?
{{< /callout >}}

Si tout se passe bien, vous devriez avoir le message suivant :

```text
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
7050e35b49f5: Pull complete
Digest: sha256:c77be1d3a47d0caf71a82dd893ee61ce01f32fc758031a6ec4cf1389248bb833
Status: Downloaded newer image for hello-world:latest

Hello from Docker!
This message shows that your installation appears to be working correctly.
...
```

{{< callout type="important" title="Réflexion" >}}
- Expliquez à quoi correspond chaque ligne de sortie.
- Que signifie **`latest`** ?
{{< /callout >}}

Allons voir maintenant le conteneur :

```bash
docker ps
```

{{< callout type="warning" title="Attention" >}}
`docker ps` n'est qu'un **alias** de `docker container ls`.
{{< /callout >}}

```text
CONTAINER ID   IMAGE   COMMAND   CREATED   STATUS   PORTS   NAMES
```

Ajoutez l'option `-a` :

```bash
docker ps -a
```

```text
CONTAINER ID   IMAGE        COMMAND  CREATED       STATUS                   PORTS      NAMES
5729f457800d   hello-world  "/hello" 7 minutes ago Exited (0) 7 minutes ago            mystifying_pike
```

{{< callout type="important" title="Réflexion" >}}
- À quoi correspond l'argument `-a` ?
- À quoi correspond le nom **`mystifying_pike`** ? *(Attention, le nom peut être différent chez vous.)*
{{< /callout >}}

Ensuite, supprimez **`mystifying_pike`**.

{{< callout type="important" title="Réflexion" >}}
Quelle commande utiliser pour supprimer **`mystifying_pike`** ?
{{< /callout >}}

---

## Manipuler un conteneur 🔧

En utilisant la commande `docker`, récupérez le tag `ex-1` de l'image `decima/mds-activity-2`.

{{< callout type="important" title="Réflexion" >}}
Quelle commande utiliser pour récupérer une image **sans la lancer** ?
{{< /callout >}}

Cette image ne nécessite pas de configuration particulière : lancez un conteneur comme vu précédemment, puis récupérez le nom du conteneur que vous avez créé, et relancez-le **sans créer de nouveau conteneur**.

Enfin, supprimez le conteneur. L'usage d'un nom choisi au hasard n'est pas pratique, **surtout pour un programme qui s'arrête tout seul**.

{{< callout type="important" title="Réflexion" >}}
- Comment supprimer automatiquement un conteneur dès lors qu'il s'arrête ?
- Comment nommer le conteneur pour qu'il soit facilement identifiable ?
{{< /callout >}}

Créez un nouveau conteneur avec la même image et nommez-le `activity-2-ex-1`.

{{< callout type="tip" title="Validation" >}}
À partir de maintenant, tous les conteneurs créés devront s'appeler `activity-2-ex-n`.
{{< /callout >}}

Supprimez le conteneur `activity-2-ex-1`.

---

## Arguments 👈

En utilisant la commande de récupération vue dans l'exercice 1, récupérez l'image `decima/mds-activity-2:ex-2`.

Lancez ce conteneur.

{{< callout type="important" title="Réflexion" >}}
Que se passe-t-il ? Que manque-t-il ?
{{< /callout >}}

{{< callout type="warning" title="Attention" >}}
Quelle est la différence entre un **point d'entrée (`ENTRYPOINT`)** et une **commande (`CMD`)** ?
{{< /callout >}}

---

## Gestion des images 🖼️

On souhaite savoir quelles images ont été récupérées et sont présentes sur la machine. Pour cela, il faut trouver les commandes possibles pour lister toutes les images stockées en local :

{{< callout type="important" title="Réflexion" >}}
Quelles sont ces 2 commandes ?
{{< /callout >}}

- Récupérez le hash complet de l'image `decima/mds-activity-2:ex-1` grâce à l'option `--no-trunc`.
- Vérifiez si le hash correspond sur le [Docker Hub](https://hub.docker.com/search).
- Supprimez l'image la plus grosse.

---

## Entrer dans un conteneur 🚪

Pour cette partie, on va lancer la commande suivante :

```bash
docker run --rm -d --name my-debian debian tail -f /dev/null
```

{{< callout type="important" title="Réflexion" >}}
Un « hash » s'affiche, à quoi correspond-il ? *(Indice : `--no-trunc`)* — pensez à conserver le hash pour la suite de cette partie.
{{< /callout >}}

{{< callout type="important" title="Réflexion" >}}
On valide ensemble les différents arguments :
- `--rm`
- `-d`
- `--name`

Quel est le nom du conteneur ? Que fait `tail -f /dev/null` ?
{{< /callout >}}

### Information sur le conteneur

Récupérez les informations du conteneur grâce à la commande :

```bash
docker container inspect CONTAINER_NAME
```

{{< callout type="note" title="Info" >}}
La suite des questions va permettre d'aiguiller votre réflexion Docker :
{{< /callout >}}

- À quoi correspond le hash retourné plus tôt ?
- Quelle commande a été exécutée ?
- Quels arguments ont été passés au conteneur ?
- Quel est l'état du conteneur ?
- Quel est le nom de l'image ?

### Exécuter une commande dans un conteneur qui tourne

Trouvez la commande qui permet d'exécuter des commandes dans un conteneur en cours d'exécution.

Lancez la commande `bash` dans le conteneur créé précédemment en **mode interactif** et allouez-lui un pseudo-TTY.

{{< callout type="important" title="Réflexion" >}}
Que signifie `tty` ?
{{< /callout >}}

---

## Partages de fichiers ↕️

Créez un fichier `motd.txt` à la racine de votre dossier, et insérez du texte dedans :

{{< callout type="note" title="Astuce" >}}
`echo "some content" > motd.txt`
{{< /callout >}}

Récupérez maintenant l'image `decima/mds-activity-2:ex-3` et lancez-la.

{{< callout type="warning" title="Attention" >}}
Une erreur est survenue. Que faut-il faire ?
{{< /callout >}}

{{< callout type="note" title="Astuce" >}}
Pour faire référence à un fichier dans le dossier courant, vous pouvez utiliser `$PWD/motd.txt`.
{{< /callout >}}

{{< callout type="important" title="Réflexion" >}}
Expliquez la syntaxe de partage de fichiers (*bind mount*).
{{< /callout >}}

---

## Serveur HTTP 🌐

L'image `decima/mds-activity-2:ex-4` est un petit serveur HTTP qui tourne sur le port `9000`.

Lancez-le en mode détaché et rendez-vous sur **`url_de_votre_serveur:9000`**.

{{< callout type="important" title="Réflexion" >}}
Que voyez-vous ?
{{< /callout >}}

Vérifiez que le conteneur tourne. Vous pouvez également regarder les logs du serveur :

{{< callout type="important" title="Réflexion" >}}
Comment accéder aux logs d'un conteneur ?
{{< /callout >}}

En utilisant la commande pour inspecter un conteneur, récupérez la valeur `IP` qui se trouve dans `NetworkSettings > Networks > bridge > IPAddress`.

Lancez la commande :

```bash
curl IP:9000
```

On souhaite faire un pont entre le port `9000` du conteneur et le port `8000` de la machine. Quels paramètres doit-on préciser dans la commande `docker run` ?

{{< callout type="important" title="Réflexion" >}}
Expliquez la syntaxe de liaison de ports (`-p`).
{{< /callout >}}

Si tout se passe bien, rendez-vous sur `url_de_votre_serveur:8000` depuis votre navigateur.

---

## Variables d'environnement 🌊

{{< callout type="important" title="Réflexion" >}}
Qu'est-ce qu'une variable d'environnement ?
{{< /callout >}}

Comme dans l'exercice précédent, on souhaite servir notre image `decima/mds-activity-2:ex-5` sur le port `8000` de la machine hôte. La variable d'environnement à modifier en conséquence est `HOST_AND_PORT`.

{{< callout type="important" title="Réflexion" >}}
Pourquoi est-ce impossible dans l'état ?
{{< /callout >}}

Choisissez le port `8001` ou faites en sorte que ce soit possible sur le port `8000`.

---

## Découverte des volumes Docker 💾

{{< callout type="important" title="Réflexion" >}}
Qu'est-ce qu'un **volume Docker** ? Quelle différence y a-t-il avec les montages de type **bind** créés précédemment ?
{{< /callout >}}

- Créez un volume Docker nommé `my-files`.
- Créez ensuite un conteneur à supprimer après arrêt (`--rm`), basé sur l'image `ubuntu:latest`, et montez le volume sur `/myData`. Vous pouvez le lancer en mode interactif/TTY directement ou de manière détachée comme vu précédemment.
- Éditez le fichier `/myData/index.html` avec le contenu suivant :

```html
<h1>Discovering Docker!</h1>
```

- Enfin, avec votre volume, créez un conteneur à partir de l'image `nginx:1.23`. Cette image expose le port `80` par défaut et sert par défaut les pages HTML qui se trouvent dans son dossier `/usr/share/nginx/html`.

---

## Mise en réseau 🕸️

Docker propose plusieurs types de réseaux ; on ne s'intéressera dans cet exercice qu'au réseau de type `bridge`.

{{< callout type="important" title="Réflexion" >}}
- Listez tous les types de réseaux qu'on peut avoir dans Docker.
- Expliquez la différence entre **`bridge`** et **`host`**.
{{< /callout >}}

- En vous aidant de la documentation Docker, créez un réseau nommé `chat`.

{{< callout type="note" title="Info" >}}
Pour cet exercice, nous avons 2 images Docker : `decima/mds-activity-2:client` et `decima/mds-activity-2:server`.

- L'image avec le tag `server` a un seul paramètre de configuration `HOST_AND_PORT` passé en variable d'environnement, qui permet de régler sur quel port et quel hôte le serveur écoute.
- L'image avec le tag `client` a un seul paramètre de configuration `SERVER` passé en variable d'environnement, qui permet de configurer sur quelle adresse et quel port le client envoie ses messages.
- Le client est configuré pour envoyer un identifiant au serveur toutes les 5 secondes, et le serveur lui répond. Cet identifiant est un **Hostname**.
{{< /callout >}}

- **Créez un conteneur serveur attaché au réseau `chat` qui sera nommé `chatserver`.**
- **Créez ensuite 3 conteneurs client attachés au réseau `chat` qui seront nommés respectivement `client1`, `client2` et `client3`.**

Pour vérifier si les conteneurs communiquent bien entre eux, pensez à regarder les logs. Vous pouvez également inspecter le réseau.

---

## Vraie application (pour aller plus loin)

{{< callout type="warning" title="Contrainte" >}}
**Sans utiliser de fichier `docker-compose.yml`.**
{{< /callout >}}

En utilisant les images officielles de MySQL et WordPress, déployez un blog fonctionnel dont les données sont persistantes :

- [`wordpress:6`](https://hub.docker.com/_/wordpress)
- [`mysql:8`](https://hub.docker.com/_/mysql)

Le blog devra être lancé sur le port `10000`.

### Version 2

Terminez de configurer WordPress puis arrêtez le conteneur `wordpress`.

En prenant les sources depuis [wordpress.org/download](https://wordpress.org/download/), déployez 2 conteneurs **`php-fpm`** et **`nginx`** pour faire tourner le projet **avec l'ancienne base de données**.
