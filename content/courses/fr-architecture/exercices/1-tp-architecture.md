---
title: "TP 1 — Découverte d'Ubuntu et commandes de base"
subtitle: "Connexion SSH, manuel `man`, navigation dans l'arborescence et manipulation de fichiers"
type: "2_exercise"
level: 1
weight: 1
---

{{< callout type="note" title="Objectif du TP" >}}
Apprendre à se connecter en SSH sur une machine Ubuntu, lire les informations système, consulter les pages de manuel (`man`) et manipuler des dossiers et fichiers en ligne de commande.
{{< /callout >}}

## 1. Questions préparatoires

1. Qu'est-ce qu'un système d'exploitation ?
2. Qu'est-ce qu'Ubuntu et pourquoi l'utiliser en environnement serveur ?
3. Qu'est-ce que le protocole **SSH** ?

## 2. Connexion SSH et message d'accueil

Connectez-vous à votre machine de TP :

```bash
ssh ubuntu@<votre-serveur>
```

1. Que représente `ubuntu` dans cette commande ?
2. Pourquoi SSH vous demande-t-il de valider l'empreinte (*fingerprint*) lors de la première connexion ?
3. Pourquoi le mot de passe ne s'affiche-t-il pas lors de la saisie ?
4. Une fois connecté, identifiez dans le message d'accueil : la version d'Ubuntu, la version du noyau Linux, le rôle du **SWAP**, le sens de `/` dans `Usage of /`, les processus et la différence entre **IPv4** et **IPv6**.

## 3. Manuel et navigation

1. Consultez la page de manuel de `ssh` (`man ssh`, touche `q` pour quitter). Quelles informations y trouve-t-on ?
2. Rappelez le sens de `/`, `~`, `..`, `.` et le rôle de l'utilisateur `root`.
3. Affichez votre chemin courant (`pwd`), remontez deux fois dans le dossier parent, listez le contenu, puis rendez-vous dans `/var`.
4. Créez un dossier `/var/learning` et entrez dedans.

## 4. Création et manipulation de fichiers

1. Créez un fichier vide `COURT-1`, ouvrez-le avec `nano`, rédigez un court avis sur le cours, enregistrez et quittez.
2. Renommez `COURT-1` en `COURS-1`.
3. Retournez dans votre *home directory* en au plus 4 caractères (`cd` ou `cd ~`).
4. Copiez récursivement `/var/learning` dans `~/cours`, puis supprimez `/var/learning` sans changer de dossier courant.

## 5. Pour aller plus loin

1. À quoi sert `apt` / `apt-get` ?
2. Installez `cmatrix`, lancez-le, puis interrompez-le avec `Ctrl+C` (`^C`). Quel signal cela envoie-t-il ?
