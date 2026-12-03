---
title: "TP 1 — Git Profile"
subtitle: "Découverte de Git en ligne de commande, branches, conflits, remote et GitHub"
type: "2_exercise"
level: 1
weight: 1
---

{{< callout type="note" title="Objectif du TP" >}}
Découvrir **Git** et ses commandes de base **sans utiliser d'interface graphique**.

Toutes les commandes Git rencontrées peuvent être ajoutées à votre mémo personnel. Prenez également le temps de répondre à chacune des questions posées.
{{< /callout >}}

## Un peu de recherche préparatoire

Nous allons utiliser la commande `git` dans le terminal de votre ordinateur.
À l'aide de la [documentation officielle de Git](https://git-scm.com/docs), explorez les différentes commandes disponibles.

- [Télécharger la GitHub Git Cheat Sheet (PDF)](../images/github-git-cheat-sheet.pdf)

## Partie 1 : Premières commandes

Le but de cette partie est de prendre en main l'outil Git en local.

### Création du projet

Créez un dossier nommé `gitProfile` à l'emplacement de votre choix, contenant un fichier `README.md`.

Ce fichier doit contenir le contenu **EXACT** suivant (nous le modifierons plus tard) :

```markdown
# Prénom NOM

Étudiant en première année BDDI à l'école-by-CCI en partenariat avec les Gobelins Paris,
Je recherche un stage puis une alternance qui me permettront d'appliquer tout ce que j'ai appris
au cours de ma première année !

## Mon expérience
<!-- on détaillera plus tard -->

## Mes études
- Bachelor BDDI - 2020-2023
<!-- on détaillera plus tard -->

## Mes hobbies
J'aime le chocolat.
```

### Initial commit

Commencez par exécuter `ls -al` dans le dossier `gitProfile`.

Nous allons maintenant initialiser un dépôt Git.

{{< callout type="tip" title="Questions" >}}
1. Trouvez la commande Git qui permet d'initialiser un projet Git local à partir du répertoire de travail (*working directory*).
2. Exécutez de nouveau `ls -al` : qu'est-ce qui a changé dans le dossier ?
3. Que contient le dossier `.git` ?
{{< /callout >}}

Regardons ensuite le statut de Git.

{{< callout type="tip" title="Questions" >}}
1. Trouvez la commande Git qui permet de connaître le statut du projet.
2. Pourquoi le fichier `README.md` apparaît-il dans *Untracked files* ?
3. Quelles sont les différentes zones (espaces) de Git ?
{{< /callout >}}

```text
On branch main
No commits yet
Untracked files:
  (use "git add <file>..." to include in what will be committed)
	README.md
nothing added to commit but untracked files present (use "git add" to track)
```

Ajoutez le fichier `README.md` à l'index (*staging area*).

{{< figure src="../images/git-stages.png" width="85%" align="center" >}}

{{< callout type="tip" title="Questions" >}}
1. Expliquez les différents « espaces » ou « zones » d'un projet Git et leur rôle (voir aussi [cette cheatsheet interactive](https://ndpsoftware.com/git-cheatsheet.html)).
2. Quel est le statut actuel du fichier après l'avoir ajouté ?
{{< /callout >}}

```text
On branch main
No commits yet
Changes to be committed:
  (use "git rm --cached <file>..." to unstage)
	new file:   README.md
```

Effectuez enfin votre premier commit avec le message suivant : `Initial commit`.

{{< callout type="tip" title="Question" >}}
Quel est le statut actuel après avoir effectué le commit ?
{{< /callout >}}

### Logs

Il est temps de regarder l'historique des commits.

{{< callout type="tip" title="Question" >}}
Quelle commande doit-on utiliser pour afficher les logs de Git ?
{{< /callout >}}

```text
commit 8f221ef000000000000000000000000 (HEAD -> main)
Author: Prenom Nom <prenom.nom@example.com>
Date:   Sun Jan 31 14:22:10 2021 +0100

    Initial commit
```

{{< callout type="note" title="Astuce" >}}
La commande `git log` dispose de plusieurs options très utiles : `--graph`, `--oneline` et `--all`. Que font ces options ?
{{< /callout >}}

### Modifier le projet

Modifiez le fichier `README.md` en remplaçant `# Prénom NOM` par :

```markdown
# Prénom: votrePrénom, NOM: votreNom
```

avec vos vraies valeurs cette fois.

{{< callout type="tip" title="Questions" >}}
1. Quel est le statut actuel ?
2. Il existe une commande permettant d'afficher toutes les différences effectuées dans un fichier. Quelle est cette commande ?
3. Que signifient les `+` et `-` au début de chaque ligne ?
{{< /callout >}}

Normalement, il n'y a que 2 lignes modifiées :

```diff
-# Prénom NOM
+# Prénom: Henri, NOM: LARGET
```

Refaites les étapes d'ajout à l'index et de commit avec le message : `Fixed: Missing first and lastname`.

En affichant les logs (`git log --oneline`), vous devez constater :

```text
* 3d11e43 (HEAD -> main) Fixed: Missing first and lastname
* 8f221ef Initial commit
```

## Partie 2 : Versioning, branches et merge

Imaginons que nous nous rendions compte que nous avions mal compris la consigne précédente (qui consistait à mettre directement `# Prénom NOM`).

Retournez sur le commit `Initial commit`.

{{< callout type="tip" title="Questions" >}}
1. Trouvez la commande qui permet de retourner sur un commit précis à partir de son identifiant (hash).
2. Qu'est-ce que `HEAD` ? Que signifie `HEAD~1` ?
{{< /callout >}}

Si tout se passe bien, le log affiche :

```text
* 3d11e43 (main) Fixed: Missing first and lastname
* 8f221ef (HEAD) Initial commit
```

Regardez le fichier `README.md` : qu'est-ce qui a changé ?

{{< callout type="tip" title="Question" >}}
Comment retourner sur la branche principale (`main` ou `master`) ?
{{< /callout >}}

Assurez-vous d'être positionné sur le commit `Initial commit`. Mettez à jour `README.md` en remplaçant `# Prénom NOM` directement par vos vrais prénom et nom (sans `Prénom:` ni `NOM:`), puis commitez avec le message `fix: my first and last name`.

Le log devrait ressembler à ceci :

```text
* be75bb5 (HEAD) fix: my first and last name
| * 808a721 (main) Fixed: Missing first and lastname
|/
* 8f221ef Initial commit
```

Avant de perdre ce commit en état *detached HEAD*, il faut l'associer à une branche.

{{< callout type="tip" title="Question" >}}
Qu'est-ce qu'une branche dans Git ?
{{< /callout >}}

Créez une branche nommée `fix-name` à partir du commit courant.

Ajoutez ensuite à la fin du fichier `README.md` :

```markdown
© Prénom NOM - 2021
```

Commitez ce changement avec le message `adding copyright`. L'arbre devrait ressembler à :

```text
* ed11102 (HEAD -> fix-name) adding copyright
* be75bb5 fix: my first and last name
| * 808a721 (main) Fixed: Missing first and lastname
|/
* 8f221ef Initial commit
```

### Merge

Retournez sur la branche principale (`main` ou `master`).

{{< callout type="tip" title="Question" >}}
Qu'est-ce qu'un *merge* dans Git ?
{{< /callout >}}

Fusionnez le travail de la branche `fix-name` dans la branche principale :

```bash
git merge fix-name
```

{{< callout type="tip" title="Question" >}}
Que se passe-t-il ?
{{< /callout >}}

```text
CONFLICT (content): Merge conflict in README.md
Automatic merge failed; fix conflicts and then commit the result.
```

Ouvrez le fichier `README.md` :

```markdown
<<<<<<< HEAD
# Prénom: Henri, NOM: LARGET
=======
# Henri LARGET
>>>>>>> fix-name
```

Un **conflit de fusion** est survenu. Pour le résoudre, il faut décider quelle version conserver et supprimer les marqueurs de conflit (`<<<<<<<`, `=======`, `>>>>>>>`).

{{< callout type="tip" title="Question" >}}
Pourquoi est-il important de prendre le temps de résoudre soigneusement un conflit ?
{{< /callout >}}

Résolvez le conflit de manière judicieuse en ne conservant que la ligne voulue, puis créez le commit de fusion : `merge commit : fix conflict`.

Enfin, supprimez la branche `fix-name`.

```text
*   c84c38f (HEAD -> main) merge commit : fix conflict
|\
| * ed11102 adding copyright
| * be75bb5 fix: my first and last name
* | 808a721 Fixed: Missing first and lastname
|/
* 8f221ef Initial commit
```

## Partie 3 : Clone et remote

Pour pouvoir pousser vers un dépôt local non-*bare* dans cet exercice, exécutez dans le dossier `gitProfile` :

```bash
git config receive.denyCurrentBranch ignore
```

Retournez dans le dossier parent de `gitProfile` et créez un clone du projet :

```bash
git clone gitProfile gitProfileCopy
```

{{< callout type="tip" title="Questions" >}}
1. Que s'est-il passé ?
2. Que contient maintenant le dossier parent ?
{{< /callout >}}

Retournez dans le dossier `gitProfile` et créez une nouvelle branche `hobbies`. Sur cette branche, modifiez la section « Mes hobbies » du fichier `README.md` et commitez (`adding my hobbies`).

```text
* 5523194 (HEAD -> hobbies) adding my hobbies
*   c84c38f (main) merge commit : fix conflict
|\
| * ed11102 adding copyright
| * be75bb5 fix: my first and last name
* | 808a721 Fixed: Missing first and lastname
|/
* 8f221ef Initial commit
```

Allez maintenant dans `../gitProfileCopy` et consultez le fichier `README.md`.

{{< callout type="tip" title="Questions" >}}
1. Le fichier a-t-il changé ?
2. Sur quelle branche êtes-vous ?
{{< /callout >}}

Mettez à jour ce clone avec le dépôt source, puis basculez sur la branche `hobbies`.

{{< callout type="tip" title="Questions" >}}
1. Quelle commande permet de récupérer les modifications d'un dépôt distant dans un clone ?
2. Qu'est-ce que `origin` ?
{{< /callout >}}

```text
* 5523194 (HEAD -> hobbies, origin/hobbies) adding my hobbies
*   c84c38f (origin/main, origin/HEAD, main) merge commit : fix conflict
|\
| * ed11102 adding copyright
| * be75bb5 fix: my first and last name
* | 808a721 Fixed: Missing first and lastname
|/
* 8f221ef Initial commit
```

La section « hobbies » est un anglicisme : remplacez le titre par `Loisirs` et commitez (`fix: hobbies to loisirs`).

```text
* 11bc614 (HEAD -> hobbies) fix: hobbies to loisirs
* 5523194 (origin/hobbies) adding my hobbies
*   c84c38f (origin/main, origin/HEAD, main) merge commit : fix conflict
|\
| * ed11102 adding copyright
| * be75bb5 fix: my first and last name
* | 808a721 Fixed: Missing first and lastname
|/
* 8f221ef Initial commit
```

Mettez maintenant à jour le projet `gitProfile` à partir de `gitProfileCopy`.

{{< callout type="tip" title="Question" >}}
Quelle commande permet d'envoyer ses commits vers le dépôt distant (`origin`) ?
{{< /callout >}}

Supprimez ensuite le dossier `gitProfileCopy`.

{{< callout type="tip" title="Question" >}}
A-t-on toujours accès au projet `gitProfile` et aux modifications poussées ?
{{< /callout >}}

## Partie 4 : GitHub

Avant de passer sur GitHub :

1. Fusionnez la branche `hobbies` dans la branche principale.
2. Créez une branche `dev` et travaillez dessus.
3. Ajoutez une image dans le projet et référencez-la dans `README.md`.
4. Présentez votre fichier final à l'enseignant.

Créez un compte [GitHub](https://github.com).

{{< callout type="warning" title="Choix du pseudonyme" >}}
Votre compte GitHub vous suivra dans votre parcours professionnel : évitez les pseudonymes peu sérieux, choisissez un identifiant propre et reconnaissable (prénom/nom ou pseudo professionnel).
{{< /callout >}}

Dans la suite, nous désignerons votre identifiant par `votrePseudo`.

1. Sur GitHub, créez un dépôt public nommé exactement `votrePseudo` (dépôt spécial de profil GitHub).
2. Configurez ce dépôt comme *remote* de votre projet local et poussez votre code dessus.
3. Rendez-vous sur `https://github.com/votrePseudo` : que voyez-vous ?

### Aspect social

Explorez les profils de développeurs et suivez des comptes qui vous intéressent (par exemple `decima`, `AlbanCrepel`, `DamienDabernat`, `Akhu`).
