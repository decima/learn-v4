---
title: "TP - Redis"
type: "2_exercise"
level: 2
weight: 2
slides: false
---

# Ressources

Un projet a été mis à disposition pour votre usage afin de réaliser les différents exercices : <https://github.com/school-of-decima/tp-redis-js-skeleton>

La bibliothèque Redis utilisée est [node-redis](https://github.com/NodeRedis/node-redis), elle contient toute la documentation nécessaire.

- **Interface admin distante** : `https://redis.h91.co`
- **URL de connexion distante** : `REDIS_URL=redis://:*********@h91.co:6379`

{{< callout type="note" >}}
**En local (stack Docker `tp-infra`)** :
- Serveur Redis : `REDIS_URL=redis://:<REDIS_PASSWORD>@localhost:6379`
- Interface Redis Insight : `http://localhost:5540`
{{< /callout >}}

{{< callout type="caution" >}}
Merci à tous d'utiliser la base logique (`SELECT <n>`) qui vous sera attribuée par le formateur. Ne pas utiliser la base 0.
{{< /callout >}}

{{< callout type="tip" >}}
**Sans installation** : ouvrez `02_tp_redis.ipynb` dans votre dossier du [playground](https://playground.h91.co). Le client est déjà connecté à votre base.
{{< /callout >}}

## Exercice 1

En reprenant la logique de [Exercice 1](/courses/fr-data-struct/exercices/3_tp_list_trees_graphs/) :

1. À l'aide d'une boucle et d'un `RPUSH`, insérer dans une liste Redis nommée `students_ex1` :

```javascript
['Henri','Evann','Clément','Thomas','Nathan','Sacha','Killian','Muhammed','Eliott','Céleste','Basile','Noam','Anh Hiep','Lucas','Ninon']
```

Pour éviter les doublons d'insertion, vous pouvez utiliser les fonctions `LTRIM` (ou `DEL`) pour vider la liste et `LLEN` pour en connaître la taille.

2. En vous aidant uniquement des fonctions Redis `RPUSH`, `RPOP` et `LLEN`, **sans tableau JS intermédiaire (uniquement des listes Redis)**, inversez l'ordre des étudiants de la liste.
3. En utilisant `LRANGE`, affichez la liste des étudiants avant et après l'inversion.

## Exercice 2

En reprenant la logique de [Exercice 2](/courses/fr-data-struct/exercices/3_tp_list_trees_graphs/) :

1. À l'aide d'une boucle et d'un `RPUSH`, insérer dans une liste Redis nommée `students_ex2` :

```javascript
['Henri','Evann','Clément','Thomas','Nathan','Sacha','Killian','Muhammed','Eliott','Céleste','Basile','Noam','Anh Hiep','Lucas','Ninon']
```

2. En vous aidant uniquement des fonctions Redis `RPUSH`, `LPOP` et `LLEN`, **sans tableau JS intermédiaire (uniquement des listes Redis)**, inversez l'ordre des étudiants.
3. En utilisant `LRANGE`, affichez la liste avant et après l'inversion.

## Données

[Télécharger `superheroes.json`](/resources/db/superheroes.json)

La suite des exercices va porter sur le fichier `superheroes.json`. Pour utiliser le fichier, enregistrez-le dans le dossier `exercices` et importez-le directement avec `require` (ou `import`) :

```js
const data = require('./superheroes.json');
console.log(data);
```

## Exercice 3

À partir du fichier `superheroes.json`, créer 6 sets :

- `champion:creation:gender` qui contiendra tous les genres possibles stockés dans le JSON.
- `champion:creation:race` qui contiendra toutes les races possibles stockées dans le JSON.
- `champion:creation:eye` qui contiendra toutes les couleurs d'yeux possibles stockées dans le JSON.
- `champion:creation:hair` qui contiendra toutes les couleurs de cheveux possibles stockées dans le JSON.
- `champion:creation:alignment` qui contiendra tous les alignements possibles des héros.
- `champion:creation:name` qui contiendra tous les mots possibles de super-héros (pour cela il va falloir séparer les noms de chaque héros en fonction des espaces et autres caractères). Puis afficher toutes les valeurs pour chaque set.

> Attention ! Certaines valeurs peuvent être `null`, vides ou contenir `"-"` comme donnée.

## Exercice 4

| Key | Value |
| --- | --- |
| name | Blade |
| alignment | good |
| combat | 90 |
| durability | 50 |
| intelligence | 63 |
| power | 40 |
| speed | 38 |
| strength | 28 |

À partir du fichier `superheroes.json`, pour chaque alignement, créer un set `hero:ALIGNMENT` qui contiendra les `id` des différents personnages du fichier.

On va également créer une Hashmap `hero:profile:{id}` qui contiendra le nom du héros, son alignement et toutes les **powerstats** (voir l'exemple ci-dessus).

## Exercice 5

À partir des données stockées dans les sets de `champion:creation:*`, sélectionnez de manière aléatoire (`SRANDMEMBER`) pour chaque propriété une valeur.

Pour le nom du héros, il sera composé de 3 mots tirés aléatoirement et mis bout à bout, par exemple : `Quantum Isis Stargirl`.

Pour les différentes statistiques du héros, il faudra générer des nombres aléatoires entre 1 et 100. Il faut enfin lui générer un ID (on utilisera le timestamp courant `Date.now()`).

Enfin, il faudra stocker le héros dans une Hashmap `champion:profile:{ID}`, puis stocker l'id du dernier héros créé à la clé `champion:current`.

À chaque fois qu'on voudra jouer un autre héros, on exécutera ce script qui créera un nouveau champion.

## Exercice 6

On va entamer un combat. En fonction de l'alignement du champion courant, on va sélectionner un héros d'un autre alignement. La phase de combat va opposer ce champion et le héros.

Comment va se dérouler le combat ? Chaque personnage a un nombre de points de vie égal à sa durabilité (`durability`).

À tour de rôle en commençant par le champion, chaque personnage va lancer `1dX` (où `X` est le score `combat`), pour définir la puissance de l'attaque.

{{< callout type="warning" >}}
**Valeurs nulles dans `superheroes.json`** : certains héros ont `combat: null` ou `durability: null` (165 héros concernés). Si le score `combat` est inconnu (`null`), utilisez une valeur par défaut de **25** ; si `durability` est inconnue (`null`), utilisez une valeur par défaut de **50**.
{{< /callout >}}

Nous venons de créer un héros :

```json
{
   "intelligence": 90,
   "strength": 75,
   "speed": 70,
   "durability": 80,
   "power": 100,
   "combat": 40
}
```

Ce héros devra lancer un dé entre 1 et 40.

Par exemple, le héros Spider-Man :

```json
{
   "intelligence": 90,
   "strength": 55,
   "speed": 67,
   "durability": 75,
   "power": 74,
   "combat": 85
}
```

Les points de vie de Spider-Man sont de 75 : il perdra donc au pire 40 points de vie par tour.

Enfin, quand le combat finit, en fonction du vainqueur, on va incrémenter le nombre de victoires du personnage (`ZINCRBY`) ainsi que son nom dans un set trié `leaderboard`.

## Exercice 7

Afficher le leaderboard avec tout en haut le meilleur combattant.

{{< callout type="tip" >}}
Utilisez la méthode `zRangeWithScores('leaderboard', 0, -1, { REV: true })` de `node-redis`.
{{< /callout >}}

Le résultat attendu est :

```markdown
| Fighter                        | Victories  |
|--------------------------------|------------|
| Rhino Corsair Kraven           | 146        |
| Mogo Wonder Poison             | 38         |
| Bizarro                        | 23         |
| Living Tribunal                | 19         |
| Deathstroke                    | 17         |
| Sinestro                       | 16         |
| Sentry                         | 16         |
| Robin VI                       | 16         |
| Lobo                           | 16         |
| Deadpool                       | 16         |
| Sandman                        | 15         |
| Red Hulk                       | 15         |
| Gladiator                      | 15         |
| Juggernaut                     | 14         |
| The Comedian                   | 13         |
| Galactus                       | 13         |
| Etrigan                        | 13         |
| Copycat                        | 13         |
| Black Flash                    | 13         |
| Man-Bat                        | 12         |
| Toad                           | 11         |
| Indigo                         | 9          |
```
