---
title: "Composer"
subtitle: "C'est quoi Composer et comment l'utiliser pour gérer les dépendances dans vos projets PHP."
type: "1_course"
level: 3
weight: 3
slides: true
hideTitle: true
hideCoverOnCourse: true
cover: "images/cover-2.png"
toc: true
---

## Composer c'est quoi ?

{{< columns >}}
{{< column width="33%" >}}
![Composer Logo](images/composer.png)
{{< /column >}}

{{< column width="67%" >}}
Composer est un gestionnaire de paquets PHP créé en 2012. Venant remplacer directement 🕸️PEAR, Composer est aujourd'hui
le plus utilisé.

On peut retrouver la liste des paquets sur [Packagist.org](https://packagist.org/)
{{< /column >}}

{{< /columns >}}

---

{{< columns >}}
{{< column width="67%" >}}
Un paquet, c'est une ~~librairie~~ **bibliothèque** de code écrite par des développeurs pour répondre à un besoin, faire
gagner du temps, apporter quelque chose à la communauté.

Par ailleurs, Composer intègre des fonctions d'**`autoload`** qui ***respectent les standards PSR-4***.

On verra leur utilisation dans la suite du cours.
{{< /column >}}

{{< column width="33%" >}}
![](images/composer-reinvent-wheel.png)
{{< /column >}}

{{< /columns >}}

---

## Installer composer

{{< columns >}}
{{< column width="50%" >}}
Composer peut être installé dans un dossier local en suivant les instructions suivantes :

```
php -r "copy('https://getcomposer.org/installer', 'composer-setup.php');"
mkdir bin
php composer-setup.php  --install-dir=bin --filename=composer
chmod a+x bin/composer
rm composer-setup.php
```
{{< /column >}}

{{< column width="50%" >}}
Toutes les commandes Composer peuvent ainsi être saisie en tapant :

```
php bin/composer COMMAND
```

Par exemple :

```
php bin/composer about
```

```
   ______
  / ____/___  ____ ___  ____  ____  ________  _____
 / /   / __ \/ __ `__ \/ __ \/ __ \/ ___/ _ \/ ___/
/ /___/ /_/ / / / / / / /_/ / /_/ (__  )  __/ /
\____/\____/_/ /_/ /_/ .___/\____/____/\___/_/
                    /_/
Composer version 2.8.12 2025-09-19 13:41:59
```
{{< /column >}}

{{< /columns >}}

---

## Usage

Quand on récupère un projet, si le projet a un fichier `composer.json`, la première étape consiste à faire un `composer install`

Pour ajouter une dépendance, il faut utiliser la commande `composer require [DEP]`

Pour supprimer une dépendance, il faut utiliser la commande `composer remove [DEP]`

Si vous souhaitez mettre à jour une dépendance, il faut utiliser la commande `composer update [DEP]`

Pour mettre à jour toutes les dépendances, il faut utiliser la commande `composer update`

---

## Quelle est la différence entre un composer.json et un composer.lock ?

Composer.json contient la version idéale qu’on veut

```json
{
"symfony/asset": "^7.2",
"symfony/console": "^7.2",
"symfony/dotenv": "^7.2",
"symfony/expression-language": "^7.2",
"symfony/flex": "^2.4",
"symfony/form": "^7.2"
}
```

Composer.lock contient la version réellement installée

```json
{
"name": "symfony/console",
"version": "v7.2.0",
"source": {
    "type": "git",
    "url": "https://github.com/symfony/console.git",
    "reference": "dccb8d251a9017d5994c988b034d3e18aaabf740"
}
}
```

---

## Autoload
Composer permet de charger automatiquement les classes PHP en respectant les standards PSR-4.
Pour cela, il faut ajouter dans le composer.json la section suivante :

```json
"autoload": {
    "psr-4": {
        "MonNamespace\\": "src/"
    }
}
```

Puis, dans le code PHP, il faut inclure le fichier `vendor/autoload.php` généré par Composer :

```php
require 'vendor/autoload.php';
use MonNamespace\MaClasse;
```

Après avoir modifié le composer.json, il faut exécuter la commande `composer dump-autoload` pour générer le fichier autoload.php.

---

## Ressources
- [Documentation officielle de Composer](https://getcomposer.org/doc/)
- [Packagist.org - Le dépôt officiel des paquets Composer](https://packagist.org/)
- [PSR-4 - Autoloading Standard](https://www.php-fig.org/psr/psr-4/)
- [Tutoriel Composer par DigitalOcean](https://www.digitalocean.com/community/tutorials/how-to-install-and-use-composer-on-ubuntu-20-04-fr)
