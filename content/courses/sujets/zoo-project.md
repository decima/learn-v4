---
title: "Projet Zoo"
subtitle: "Projet PHP orienté objet : Composer (PSR-4), héritage, classes abstraites, interfaces et méthodes statiques"
type: "2_exercise"
weight: 20
slides: false
toc: true
aliases:
  - /sujets/zoo-project/
---

## Étape 1 : Installation

### Architecture

Créez un nouveau dossier et, dedans, un fichier `composer.json` avec le contenu suivant :

```json
{
    "name": "votre-nom/zoo",
    "autoload": {
        "psr-4": {
            "App\\": "src"
        }
    }
}
```

Pour la suite du projet, le dossier aura cette structure :

```text
.
├── app.php
├── composer.json
└── src
```

Dans le fichier `app.php`, ajoutez le contenu suivant :

```php
<?php
require __DIR__ . '/vendor/autoload.php';

// Here comes your code.
```

Pour tester votre travail, exécutez :

```bash
php app.php
```

À cette étape du projet, ce fichier lance une erreur. C'est normal.

### Initialisation de Git

On va définir le dossier comme étant un projet Git :

```bash
git init
```

La totalité du projet doit être commitée avec la commande `git commit -m "mon message de commit"`.

À chaque fin d'étape, pensez à commiter avec un message **explicite**.

### Mise en place de Composer

Initialisez le projet en faisant un `composer install` dans le répertoire du projet.

Cela aura pour conséquence de créer un dossier `vendor` qui **ne doit pas être commité** (pensez au `.gitignore`).

À partir de maintenant, tester vos instances se fera dans le fichier `app.php`, et les classes devront être déclarées dans le namespace `App` dans le dossier `src/`.

{{< callout type="tip" >}}
On n'oublie pas de commiter !
{{< /callout >}}

---

## Étape 2 : Des animaux en pagaille

On va commencer par créer une classe abstraite `App\Animal`.

Cette classe aura :

- un attribut `name`, privé, qui sera défini au constructeur, et un accesseur en lecture seulement ;
- une méthode protégée abstraite appelée `getNoise()` qui ne prendra pas de paramètres et renverra une chaîne de caractères — ⚠️ il faut typer ses valeurs de retour ;
- une méthode publique appelée `noise()` qui fera un appel à la méthode précédemment créée et renverra son résultat.

On va également créer des classes qui vont hériter de la classe `App\Animal` :

- `App\Animals\Fish`
- `App\Animals\BubbleFish`
- `App\Animals\CatFish`
- `App\Animals\ClownFish`
- `App\Animals\Whale`
- `App\Animals\Zebra`
- `App\Animals\Elephant`
- `App\Animals\Parrot`
- `App\Animals\Dove`

et implémenter les différentes méthodes de la classe dont elles héritent.

{{< callout type="warning" >}}
On veut pousser l'héritage plus loin avec certains animaux en particulier, sans faire de classes abstraites.
{{< /callout >}}

**Lexique des cris d'animaux :**

- L'éléphant : `toooooout`
- Le zèbre : `hiiiii`
- Le poisson : `bloubloublou`
- La baleine : `splash`
- Le perroquet : `coco`
- La colombe : `Rou Rouuu`

### Test du code

Pour tester le code effectué, modifiez le fichier `app.php` :

- Instanciez un tableau `$animals` qui contiendra 5 poissons, 3 poissons bulle, 2 poissons-chats, 1 poisson-clown, 2 éléphants, 1 zèbre, 10 perroquets et 2 colombes.
- Une fois cela fait, avec une simple boucle sur le tableau `$animals`, affichez le nom de chaque animal et son cri.

{{< callout type="tip" >}}
On n'oublie pas de commiter !
{{< /callout >}}

---

## Étape 3 : Des enclos adaptés

On veut maintenant savoir si les enclos sont adaptés aux besoins. Notre Zoo aura 3 enclos :

- `Aquarium`
- `Aviary` (volière)
- `Fence` (enclos terrestre)

La règle est simple : si un animal peut voler, il faut le mettre dans la volière ; s'il peut marcher, il faut le mettre dans un enclos ; et s'il ne peut que nager, il faut le mettre dans l'aquarium.

---

On va donc créer des interfaces : `App\Interfaces\CanSwim`, `App\Interfaces\CanFly`, `App\Interfaces\CanWalk`.

Ces interfaces ne déclareront pas de méthodes supplémentaires. Ajoutez une ou plusieurs de ces interfaces aux différentes classes.

---

Il faut créer une classe `Enclosure` qui va contenir un tableau `$animals`, avec une méthode `addAnimal()` qui prendra un `Animal` en paramètre, et une méthode `__toString()` qui permettra de voir (et d'entendre crier) les animaux !

---

On va enfin créer une classe `App\Zoo` qui aura 3 attributs privés statiques de type `Enclosure` : `aquarium`, `aviary` et `fence`. Par défaut, ces propriétés sont à `null`.

- Cette classe aura 3 méthodes statiques pour récupérer l'aquarium, la volière et l'enclos.
- Créez la méthode statique publique `addAnimal()` qui permettra de mettre un `Animal` dans l'enclos correspondant en fonction des interfaces qu'il implémente (l'enclos devra être instancié pour l'occasion, et seulement à ce moment).
- Pour terminer cette partie, créez une méthode statique `visitTheZoo()` qui affichera le contenu des différents enclos.

### Test du code

Modifiez l'affichage précédent dans `app.php` pour que, cette fois, chaque animal soit ajouté à la classe `Zoo`.

{{< callout type="tip" >}}
On n'oublie pas de commiter !
{{< /callout >}}

---

## Rendu

Envoyez votre code sur GitHub dans un dépôt partagé avec `@decima`.
