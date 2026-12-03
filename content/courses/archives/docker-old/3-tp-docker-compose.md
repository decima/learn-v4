---
title: "TP 2 — Orchestration avec Docker Compose"
subtitle: "Déployer une stack complète Nginx, PHP-FPM, MySQL et phpMyAdmin"
type: "2_exercise"
level: 2
weight: 3
---

Ce TP est la suite directe du [TP 1 — Premiers pas avec Docker](/courses/archives/docker-old/2-tp-docker/).

## 1. Découverte de Docker Compose

**Docker Compose** est un outil permettant de définir et d'orchestrer plusieurs conteneurs Docker à partir d'un fichier déclaratif `compose.yaml` (ou `docker-compose.yml`).

{{< callout type="tip" title="Questions" >}}
1. Qu'est-ce que Docker Compose ?
2. Quelles sont les 4 principales sections d'un fichier `compose.yaml` ?
3. Qu'est-ce qu'un orchestrateur ?
{{< /callout >}}

Dans ce TP, nous allons orchestrer une stack applicative complète pour faire tourner une application Symfony : **Nginx** + **PHP-FPM** + **MySQL** (+ **phpMyAdmin** en développement).

## 2. Préparation du projet

Créez un dossier de travail (ou clonez un projet Symfony existant), puis assurez-vous que les fichiers suivants ne sont **pas** ignorés par `.gitignore` afin de versionner votre infrastructure :

- `compose.yaml` (ou `docker-compose.yml`)
- `Dockerfile`
- `nginx.conf`

## 3. Service MySQL

Créez un fichier `compose.yaml` avec le squelette suivant :

```yaml
volumes:
  dbstorage:

services:
  database:
    image: mysql:8.0
    volumes:
      - dbstorage:/var/lib/mysql
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: password
      MYSQL_DATABASE: db
    ports:
      - "13306:3306"
```

{{< callout type="tip" title="Question" >}}
Expliquez le rôle de chaque clé dans ce fichier `compose.yaml` (`volumes`, `services`, `image`, `restart`, `environment`, `ports`).
{{< /callout >}}

Démarrez le service :

```bash
docker compose up
```

Essayez ensuite de vous connecter à la base de données depuis votre IDE (PhpStorm / DataGrip) ou un client SQL.

{{< callout type="tip" title="Question" >}}
Avec quel hôte, quel port et quels identifiants vous connectez-vous à cette base de données depuis votre machine hôte ?
{{< /callout >}}

## 4. Service phpMyAdmin

Pour faciliter l'exploration de la base en développement, ajoutez un service `phpmyadmin` sous `services:` :

```yaml
  phpmyadmin:
    image: phpmyadmin/phpmyadmin
    environment:
      PMA_HOST: database
      PMA_USER: root
      PMA_PASSWORD: password
    ports:
      - "18080:80"
```

Rendez-vous sur `http://localhost:18080/`.

{{< callout type="warning" title="Question sécurité" >}}
Pourquoi ne faut-il **jamais** déployer un service `phpmyadmin` configuré de cette manière en production ?
{{< /callout >}}

Arrêtez l'exécution (`Ctrl+C`) et relancez la stack en arrière-plan avec `-d`.

### Commandes Docker Compose à connaître

Expliquez ce que réalise chacune des commandes suivantes :

- `docker compose up -d`
- `docker compose down`
- `docker compose up -d --force-recreate`
- `docker compose stop database`
- `docker compose ps`
- `docker compose logs -f --tail=10 phpmyadmin`

## 5. Service PHP-FPM (image personnalisée via `Dockerfile`)

L'image officielle [PHP-FPM](https://www.php.net/manual/fr/install.fpm.php) est volontairement minimaliste : elle ne contient pas les extensions nécessaires à Symfony (`pdo_mysql`, `zip`, `intl`, etc.) ni Composer. Nous allons donc construire notre propre image.

Créez un fichier `Dockerfile` à la racine du projet :

```dockerfile
FROM php:8.3-fpm

COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

RUN apt-get update && \
    apt-get install -y --no-install-recommends git unzip libzip-dev libicu-dev && \
    docker-php-ext-install pdo pdo_mysql zip intl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /my_app
```

{{< callout type="tip" title="Questions" >}}
1. Qu'est-ce qu'un `Dockerfile` ? Que fait chaque instruction (`FROM`, `COPY --from`, `RUN`, `WORKDIR`) ?
2. Expliquez le principe des couches (*layers*) et de l'héritage dans une image Docker.
{{< /callout >}}

Ajoutez le service `php` dans votre `compose.yaml` :

```yaml
  php:
    build: .
    volumes:
      - ./:/my_app
```

## 6. Service Nginx

Dans le TP 1, nous avions lancé Nginx avec :

```bash
docker run --rm -d -p 8081:80 -v "$PWD/site:/usr/share/nginx/html" --name mysite nginx:alpine
```

Ce qui correspond en `compose.yaml` à :

```yaml
  nginx:
    image: nginx:alpine
    ports:
      - "8081:80"
    volumes:
      - ./site:/usr/share/nginx/html
```

Nous allons adapter ce service pour servir notre application Symfony via PHP-FPM.

Créez d'abord un fichier `nginx.conf` :

```nginx
server {
    listen 80;
    root /my_app/public;
    index index.php index.html;

    client_max_body_size 64m;
    charset utf-8;

    location / {
        try_files $uri /index.php$is_args$args;
    }

    error_page 404 /index.php;

    location ~ ^/index\.php(/|$) {
        fastcgi_pass php:9000;
        fastcgi_index index.php;
        fastcgi_param SCRIPT_FILENAME $realpath_root$fastcgi_script_name;
        fastcgi_split_path_info ^(.+\.php)(/.*)$;
        fastcgi_param DOCUMENT_ROOT $realpath_root;
        include fastcgi_params;
        internal;
    }

    location ~ \.php$ {
        return 404;
    }
}
```

Adaptez ensuite le service `nginx` dans `compose.yaml` selon les consignes suivantes :

- Retirer le montage du dossier `./site`.
- Monter `./nginx.conf` sur `/etc/nginx/conf.d/default.conf`.
- Monter le dossier `./public` du projet sur `/my_app/public`.
- Exposer le port `80` du conteneur sur le port `18081` de la machine hôte.

## 7. Installation des dépendances et migrations

Lancez ou reconstruisez votre stack (`docker compose up -d --build`), puis exécutez Composer et les migrations Doctrine à l'intérieur du conteneur `php` :

```bash
docker compose exec php composer install
docker compose exec php bin/console doctrine:migrations:migrate
```

Ouvrez ensuite `http://localhost:18081/` pour vérifier que votre application fonctionne !

## 8. Pour aller plus loin

- Qu'est-ce que **Docker Swarm** ?
- Qu'est-ce que **Kubernetes** ? Quel est son lien avec Docker ?
- Comment cloisonner la base de données dans un réseau Docker `backend` interne pour qu'elle ne soit pas exposée directement sur le réseau `frontend` ?
