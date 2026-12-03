---
title: "Activité 4 — Docker-compose"
subtitle: "Reproduire tous les exercices de l'Activité 2 dans un unique fichier docker-compose.yml (services, volumes, réseaux, replicas)"
type: "2_exercise"
level: 3
weight: 40
---

## Hello compose

{{< callout type="note" title="Commandes essentielles" >}}
Les commandes à connaître pour utiliser `docker compose` sont les suivantes :
`up` / `down` / `exec` / `logs` / `stop` / `rm` / `build` / `pull` / `ps`.

Que font chacune de ces commandes ?
{{< /callout >}}

Voici une configuration minimale pour un `docker-compose.yml` — lancez-la :

```yaml
version: "3.8"
services:
  hello:
    image: hello-world
```

---

## Personne n'aime les reboots

Cet exercice reprend tout ce qui a été fait dans l'[Activité 2 — Lancer des applications Docker](/courses/fr-docker/exercices/2-lancer-applications/).

Toute cette partie sera réalisée dans un fichier unique **`docker-compose.yml`** dans le dossier `act4-reboot`.

### 1. Manipuler un conteneur 🔧

Dans le dossier, créez une configuration **docker-compose** qui permet de lancer un service nommé `ex1` avec l'image `decima/mds-activity-2:ex-1`.

{{< callout type="important" title="Réflexion" >}}
Quel est le **nom du conteneur** généré par Docker Compose ?
{{< /callout >}}

Lancez le conteneur avec la commande `up`, puis n'oubliez pas de l'arrêter et de le supprimer (`down`).

### 2. Arguments 👉

Toujours dans le même fichier, rajoutez un service `ex2` qui lancera un conteneur basé sur l'image `decima/mds-activity-2:ex-2`.

**On souhaite, pour cet exercice-là, ne lancer que ce service et non l'autre.**

### Entrer dans le conteneur 🚪

Toujours dans ce fichier, transformez la commande suivante en configuration `docker-compose` et nommez le service `tmp1` :

```bash
docker run --name my-debian debian tail -f /dev/null
```

{{< callout type="important" title="Réflexion" >}}
Comment définir un **nom spécifique** au conteneur dans `docker-compose.yml` ?
{{< /callout >}}

À l'aide de la commande `exec` de **docker compose**, entrez dans le conteneur.

### 3. Partage de fichiers ↔️

Créez un fichier `motd.txt` dans votre dossier et insérez du texte dedans :

{{< callout type="note" title="Astuce" >}}
`echo "some awesome content" > motd.txt`
{{< /callout >}}

Créez le service `ex3` qui lancera l'image `decima/mds-activity-2:ex-3`.

### 4. Serveur HTTP

L'image `decima/mds-activity-2:ex-4` est un petit serveur HTTP qui tourne sur le port `9000`. Créez un service `ex4`.

{{< callout type="important" title="Réflexion" >}}
Que se passe-t-il si je définis le partage de ports sous cette syntaxe : `127.0.0.1:8000:9000` ?
{{< /callout >}}

### 5. Variables d'environnement 🌊

#### Via `docker-compose.yml`

Cette partie requiert un service `ex5-1` sur le port `8000` de la machine hôte. Définissez la variable d'environnement `HOST_AND_PORT` directement dans le `docker-compose.yml`.

#### Via un fichier `.env`

Cette partie requiert un service `ex5-2` sur le port `8000` de la machine hôte.

- Créez un fichier `.env.ex-5` (exemple de nom) qui contiendra la variable d'environnement `HOST_AND_PORT=XXXX`.
- Faites un lien (`env_file`) entre le fichier créé et le `docker-compose.yml`.

### Découverte des volumes Docker 💾

#### Volume interne

- Déclarez un volume dans la configuration qui s'appellera **`tmp-data`**.
- Ce volume doit être attaché au service `tmp2-editor`, basé sur **`ubuntu`**, dans le dossier **`/myData`**.
- Créez également un second service `tmp2-server`, basé sur `nginx:1.23`, en exposant le port `80` sur le port `8010`. Le volume devra être monté dans le dossier servi par Nginx (`/usr/share/nginx/html`).
- Éditez un fichier `index.html` avec le service `tmp2-editor` et ajoutez le contenu suivant :

```html
<h1>Discovering Docker Compose!</h1>
```

{{< callout type="note" title="Astuce" >}}
Peut-être peut-on utiliser une image **déjà existante** (comme `helper/text-editor:1.0` créée à l'Activité 3) ?
{{< /callout >}}

Vérifiez que le contenu est bien servi sur le port `8010` de la machine.

### Mise en réseau 🕸️

Créez 2 réseaux : `mynet-a` et `mynet-b`.

{{< callout type="note" title="Info" >}}
Pour cet exercice, nous utilisons les 2 images `decima/mds-activity-2:client` et `decima/mds-activity-2:server` :
- `server` accepte `HOST_AND_PORT` en variable d'environnement ;
- `client` accepte `SERVER` en variable d'environnement et envoie son **Hostname** toutes les 5 secondes au serveur.
{{< /callout >}}

- Créez un service `ex6-server` qui sera attaché aux 2 réseaux `mynet-a` et `mynet-b`.
- Créez un service `ex6-client-a` qui sera attaché au réseau `mynet-a`.
- Créez un service `ex6-client-b` qui sera attaché au réseau `mynet-b`.
- **Enfin, configurez le service `ex6-server` pour que le conteneur soit lancé 5 fois (sans créer plusieurs services).**

### Exemple de correction

<details>
<summary><strong>Voir un exemple de <code>docker-compose.yml</code></strong></summary>

```yaml
version: "3.7"
networks:
  my-ex6-net:
volumes:
  nginx_data: ~
services:
  ex1:
    image: decima/mds-activity-2:ex-1
  ex2:
    image: decima/mds-activity-2:ex-2
    command: Henri
  tmp1:
    image: debian
    command: tail -f /dev/null
  ex3:
    image: decima/mds-activity-2:ex-3
    volumes:
      - ./motd.txt:/data/motd.txt
  ex4:
    image: decima/mds-activity-2:ex-4
    ports:
      - 9004:9000
  ex5_1:
    image: decima/mds-activity-2:ex-5
    environment:
      - "HOST_AND_PORT=0.0.0.0:9006"
    ports:
      - 9005:9006
  ex5_2:
    image: decima/mds-activity-2:ex-5
    environment:
      - "HOST_AND_PORT=0.0.0.0:9006"
    ports:
      - 9006:9006
  tmp2_editor:
    image: alpine
    volumes:
      - nginx_data:/data
    command: tail -f /dev/null
  tmp2_server:
    image: nginx:alpine
    ports:
      - 9007:80
    volumes:
      - nginx_data:/usr/share/nginx/html
  ex6-server:
    image: decima/mds-activity-2:server
    deploy:
      replicas: 5
    environment:
      HOST_AND_PORT: 0.0.0.0:9000
    networks:
      - my-ex6-net
  ex6-client-a:
    image: decima/mds-activity-2:client
    environment:
      SERVER: ex6-server:9000
    restart: always
    networks:
      - my-ex6-net
  ex6-client-b:
    image: decima/mds-activity-2:client
    environment:
      SERVER: ex6-server:9000
    restart: always
    networks:
      - my-ex6-net
```

</details>

---

## Démo Swarm

Pour rejoindre un cluster Docker Swarm existant en tant que worker :

```bash
docker swarm join --token <SWARM_WORKER_TOKEN> <MANAGER_IP>:2377
```
