---
title: "A priori on va faire du PHP ensemble..."
weight: 2
---
![PHP reaction](/guide/php-reaction.gif)

Si vous lisez ces lignes, c’est que vous avez la (mal)chance d’avoir un cours avec moi, et on va avoir besoin de PHP.
Pour gagner du temps, si vous utilisez vos machines, **veuillez vous assurer d’avoir tous les outils à votre disposition.**

Pour les besoins du cours, nous travaillons avec **PHP 8.4+ / 8.5** *(idéalement PHP 8.5)*, accompagné des extensions nécessaires à SQLite et Symfony.

{{< callout type="important" >}}
En votre qualité d’étudiant, vous pouvez télécharger et installer **phpstorm** l’IDE JetBrains **GRATUITEMENT**.
{{< /callout >}}

## Linux 🐧

### Ubuntu (avec APT)

Il faut d'abord ajouter le [PPA PHP de Ondrej Sury](https://deb.sury.org/), le PPA le plus maintenu à jour avec PHP.

```shell
sudo add-apt-repository ppa:ondrej/php
sudo apt-get update
```

Une fois les dépôts mis à jour, il ne reste plus qu'à installer PHP et les extensions nécessaires (SQLite et Symfony) :

```shell
sudo apt-get install php8.5-common php8.5-cli php8.5-sqlite3 php8.5-xml php8.5-mbstring php8.5-curl php8.5-zip php8.5-intl
```

### Autre ?

N’hésitez pas à me contacter via discord ou via le menu de [Contact](/about/contact/)

## MacOS 🍏🍎

Le plus simple pour installer PHP 8 sur Mac OSX est d'installer d'abord Homebrew.
Une fois installé, lancez la commande dans le terminal :

```shell
brew install php@8.5
```

## Windows 🤢

Pas de chance pour vous mais on va quand-même s’en sortir 💪.

{{< callout type="caution" title="NOTA BENE" >}}
On n'a pas besoin de Wamp/xampp/autre bouses windows.
{{< /callout >}}

### Chocolatey 🍫

Une solution simple reste à utiliser [Chocolatey](https://chocolatey.org/)
Installez Chocolatey puis lancez la commande d'installation du
paquet [PHP](https://community.chocolatey.org/packages/php) suivante dans l'invite de commande :

```shell
choco install php
```

### Manuellement 🔧

Pour faciliter l’usage de windows, je vous recommande
d’installer [gitforwindows avec git bash](https://gitforwindows.org/)

[Git for Windows](https://gitforwindows.org/)

Ce programme vous permet d’avoir un terminal proche des autres systèmes.

---

**Une fois cela fait, rendez vous sur**

[PHP For Windows: Binaries and sources Releases](https://windows.php.net/download/)

et téléchargez la dernière version de PHP 8.5 (*VS17 x64 Non Thread Safe*), en version **NON THREAD SAFE**.

Dé-archivez l’archive, et déplacez le dossier à la racine de `C:/` et nommez le `php`.

Lancez Gitbash et tapez la commande suivante :

```bash
echo 'PATH=/c/php:$PATH' >> ~/.bashrc
```

Relancez le terminal, et normalement vous devriez avoir PHP.

## Docker 🐳

Vous pouvez utiliser docker si vous le souhaitez.
Pour cela, il faudra récupérer l’image docker de php :

```shell
docker pull php:8.5-alpine
```

À partir de là, vous pouvez définir un alias dans votre terminal (`~/.bashrc` ou `~/.zshrc`) pour exécuter `php` directement via Docker :

```shell
alias php='docker run --rm -it -v "$(pwd)":/app -w /app -p 8000:8000 php:8.5-alpine php'
```

Ou lancer un shell interactif dans le conteneur :

```shell
docker run --rm -it -v "$(pwd)":/app -w /app -p 8000:8000 php:8.5-alpine ash
```

### Vérifier sa configuration

Une fois installé, pour tester, vous pouvez lancer la commande :

```shell
php -v
```

Si ce message s’affiche, c’est que tout est bon :

```text
PHP 8.5.0 (cli) (built: Nov 20 2025 19:49:31) (NTS)
Copyright (c) The PHP Group
Built by https://github.com/docker-library/php
Zend Engine v4.5.0, Copyright (c) Zend Technologies
    with Zend OPcache v8.5.0, Copyright (c), by Zend Technologies
```

Pour vérifier que tout est ok :

```shell
php -m
```

```shell
...
pdo_sqlite
...
sqlite3
...
```

Sinon, contactez-moi via les [règles pour me contacter](/about/contact/)
