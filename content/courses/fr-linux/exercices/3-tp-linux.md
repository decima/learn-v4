---
title: "TP 3 — Git en ligne de commande sous Linux"
subtitle: "Initialisation, index, commits, branches, conflits de fusion, clone et dépôt distant"
type: "2_exercise"
level: 3
weight: 3
---

{{< callout type="note" title="Objectif du TP" >}}
Découvrir **Git** et ses commandes de base en ligne de commande sous Linux, sans interface graphique.

*(Une version dédiée et complète de ce TP est également disponible dans le module [Git & GitHub](/courses/fr-git/exercices/1-tp-git/).)*
{{< /callout >}}

## Recherche préparatoire

Explorez la [documentation officielle de Git](https://git-scm.com/docs) et gardez sous la main la [GitHub Git Cheat Sheet (PDF)](../images/github-git-cheat-sheet.pdf).

## Partie 1 : Premières commandes locales

1. Créez un dossier `gitProfile` et un fichier `README.md` contenant :

```markdown
# Prénom NOM

Étudiant en informatique.

## Mon expérience
<!-- à compléter -->

## Mes études
- Bachelor BDDI

## Mes hobbies
J'aime le chocolat.
```

2. Exécutez `ls -al`, puis initialisez le dépôt Git (`git init`) et relancez `ls -al` : que contient le dossier `.git` ?
3. Vérifiez l'état du dépôt (`git status`) : pourquoi `README.md` est-il *Untracked* ?
4. Ajoutez `README.md` à l'index (*staging area*) puis effectuez votre premier commit avec le message `Initial commit`.

{{< figure src="../images/git-stages.png" width="85%" align="center" >}}

5. Consultez l'historique avec `git log`, puis testez les options `--graph`, `--oneline` et `--all`.
6. Modifiez la première ligne de `README.md` en `# Prénom: VotrePrénom, NOM: VotreNom`, inspectez les différences avec `git diff`, puis commitez (`Fixed: Missing first and lastname`).

## Partie 2 : Branches et résolution de conflit

1. Revenez sur le commit `Initial commit` grâce à son hash (`git checkout <hash>`). Qu'est-ce que `HEAD` ? Que signifie `HEAD~1` ?
2. Remplacez `# Prénom NOM` directement par `# VotrePrénom VotreNom` et commitez (`fix: my first and last name`).
3. Créez une branche `fix-name` à partir de ce commit, ajoutez une ligne `© Prénom NOM` en fin de fichier et commitez (`adding copyright`).
4. Retournez sur la branche principale (`main` ou `master`) et lancez :

```bash
git merge fix-name
```

5. Un **conflit de fusion** apparaît dans `README.md` (`<<<<<<<`, `=======`, `>>>>>>>`). Résolvez-le proprement, ajoutez le fichier résolu, créez le commit de fusion (`merge commit : fix conflict`), puis supprimez la branche `fix-name`.

## Partie 3 : Clone et remote local

1. Dans `gitProfile`, autorisez le push local pour l'exercice :

```bash
git config receive.denyCurrentBranch ignore
```

2. Depuis le dossier parent, clonez le dépôt :

```bash
git clone gitProfile gitProfileCopy
```

3. Dans `gitProfile`, créez une branche `hobbies`, modifiez la section hobbies et commitez.
4. Dans `gitProfileCopy`, récupérez les nouveautés (`git fetch` / `git pull`), basculez sur `hobbies`, renommez *hobbies* en *Loisirs*, commitez et poussez (`git push`) vers `origin`.
5. Supprimez `gitProfileCopy` et vérifiez que les modifications sont bien présentes dans `gitProfile`.
