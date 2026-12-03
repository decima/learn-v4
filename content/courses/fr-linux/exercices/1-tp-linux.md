---
title: "TP 1 — Connexion SSH et commandes de base Linux"
subtitle: "Découvrir Ubuntu, le manuel `man`, la navigation et la manipulation de fichiers"
type: "2_exercise"
level: 1
weight: 1
---

{{< callout type="note" title="Objectif du TP" >}}
- Apprendre les commandes de base de GNU/Linux (navigation : `ls`, `cd`, `pwd`, manipulation : `mkdir`, `touch`, `cp`, `mv`, `rm`, lecture : `cat`, `more`, `less`).
- Se connecter en SSH à une machine Ubuntu et lancer des commandes dans un terminal.
- Répondre aux questions au fil du TP dans un document récapitulatif (Markdown de préférence).
{{< /callout >}}

## 1. Travail de recherche préparatoire

Avant de commencer les manipulations, répondez aux questions suivantes :

1. Qu'est-ce qu'un système d'exploitation ?
2. Qu'est-ce qu'Ubuntu ?
3. Pourquoi avoir choisi Ubuntu pour ce cours ?
4. Qu'est-ce que SSH ?

## 2. Connexion à la machine Ubuntu

Pour les besoins du cours, une machine Ubuntu accessible en SSH (ou une VM locale) est mise à disposition :

```bash
ssh ubuntu@<votre-serveur>
```

{{< callout type="tip" title="Questions" >}}
1. À quoi correspond `ubuntu` dans la commande ci-dessus ?
2. Lors de la toute première connexion, le message suivant s'affiche :
{{< /callout >}}

```text
The authenticity of host '<votre-serveur> (1.2.3.4)' can't be established.
ECDSA key fingerprint is SHA256:adjwEA8qrkxYRniJKq8XmKoQtkmAuwMBoNMHUviAgoM.
Are you sure you want to continue connecting (yes/no/[fingerprint])?
```

{{< callout type="tip" title="Questions" >}}
1. Pourquoi ce message s'affiche-t-il ?
2. Qu'est-ce que `1.2.3.4` ?
3. Quelle est la réponse appropriée à ce message ?
4. Saisissez le mot de passe communiqué en cours : pourquoi les caractères ne s'affichent-ils pas lors de la saisie ?
{{< /callout >}}

## 3. Découverte du message d'accueil (MOTD)

Une fois connecté, un message d'accueil s'affiche :

```text
Welcome to Ubuntu 24.04 LTS (GNU/Linux 6.8.0-kvm x86_64)
```

{{< callout type="tip" title="Question" >}}
Quelle est la différence entre la version de la distribution (`24.04 LTS`) et la version du noyau (`6.8.0-kvm`) ?
{{< /callout >}}

### Informations système

```text
System load:  0.01              Processes:             82
Usage of /:   7.5% of 17.88GB   Users logged in:       1
Memory usage: 7%                IPv4 address for ens2: 1.2.3.4
Swap usage:   0%                IPv6 address for ens2: fe80::1
```

{{< callout type="tip" title="Questions" >}}
1. Qu'est-ce que le **SWAP** ?
2. Que représente `/` dans `Usage of /` ?
3. Que sont les **processus** ?
4. Quelle est la différence entre une adresse **IPv4** et une adresse **IPv6** ?
{{< /callout >}}

Le prompt apparaît enfin :

```text
ubuntu@tp1:~$
```

Vous êtes prêt à saisir vos premières commandes !

## 4. Les commandes utiles

Planning de l'exercice :

1. Découvrir le manuel (`man`)
2. Naviguer jusqu'au dossier `/var`
3. Créer un dossier `learning` dans `/var`
4. Écrire dans un fichier `COURS-1` (sans extension)

### Découverte du manuel

Le manuel Linux est accessible directement en ligne de commande :

```bash
man <commande>
# Exemple :
man ssh
```

*(Touche `q` pour quitter, flèches directionnelles pour naviguer.)*

Il existe une page de manuel pour presque toutes les commandes, y compris `man man` !

{{< callout type="tip" title="Question" >}}
Quelles grandes sections trouve-t-on généralement dans une page de manuel (`NAME`, `SYNOPSIS`, `DESCRIPTION`, `OPTIONS`…) ?
{{< /callout >}}

### Naviguer dans le système

Avant de manipuler, assurez-vous de bien connaître :

- `root dir` (`/`) · `home dir` (`~`) · `parent dir` (`..`) · `working dir` (`.`)
- Qui est `root` ?
- Que font les commandes `pwd`, `cd`, `ls`, `mkdir` et `sudo` ? *(Utilisez `man` en cas de doute !)*

Étapes à réaliser :

1. Affichez votre chemin courant.
2. Remontez dans le dossier parent, affichez le chemin, puis remontez encore une fois dans le dossier parent.
3. Affichez le contenu du dossier courant ainsi que son chemin.
4. Rendez-vous dans `/var`.
5. Créez le dossier `learning` (avec les droits adaptés si nécessaire) et entrez dedans.

### Écrire et manipuler un fichier

Cherchez le rôle des commandes : `nano`, `touch`, `mv`, `cp`, `rm` *(rappel : `^C` signifie `Ctrl + C`)*.

1. Créez un fichier vide nommé `COURT-1`.
2. Ouvrez-le avec `nano`, ajoutez un petit texte donnant votre avis sur le cours, enregistrez puis fermez l'éditeur.
3. Renommez le fichier `COURT-1` en `COURS-1`.
4. Retournez rapidement (en au plus 4 caractères !) dans votre dossier personnel (*home*).
5. Effectuez une copie récursive du dossier `/var/learning` dans un sous-dossier `cours` de votre dossier personnel.
6. Supprimez enfin le dossier `/var/learning` **sans changer de dossier courant**.

## 5. Pour aller plus loin

{{< callout type="tip" title="Questions" >}}
1. Qu'est-ce que `apt` / `apt-get` ?
2. Installez le paquet `cmatrix`, lancez la commande `cmatrix`, puis quittez-la avec `Ctrl + C` (`^C`). Que fait précisément `Ctrl + C` (quel signal envoie-t-il au processus) ?
{{< /callout >}}
