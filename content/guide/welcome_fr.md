---
title: "Welcome et pré-requis"
weight: 1
---
Si vous lisez ceci, c'est que vous avez la (mal)*chance* d'avoir cours avec moi cette année.

Avant le début du cours, nous allons installer et vérifier que tout fonctionne sur votre poste. La procédure ci-dessous dépend de votre système d'exploitation, l'objectif étant de disposer d'un **client SSH** opérationnel.

Pour comprendre le fonctionnement de SSH, consultez le guide dédié : [SSH, c'est quoi ?](/guide/ssh_fr/).

## Sous Windows 🪟

Installez **Git Bash** via [Git for Windows](https://gitforwindows.org/) :

- Git for Windows fournit un émulateur de terminal Bash léger ainsi que les outils `git` et `ssh` en ligne de commande.
- Une fois installé, lancez l'application **Git Bash**.

Vous pouvez également utiliser le client OpenSSH intégré à **Windows Terminal / PowerShell**, ou [PuTTY](https://www.putty.org/).

## Sous Linux ou macOS 🐧🍏

Il n'y a rien à installer : ouvrez simplement votre application **Terminal** (le client `ssh` est déjà installé par défaut).

## Vérifier votre installation SSH

Une fois votre terminal ouvert, vérifiez que le client SSH répond correctement :

```bash
ssh -V
```

Vous devriez voir apparaître la version d'OpenSSH installée (par exemple `OpenSSH_9.x`).

## Utilisation des serveurs pédagogiques

Pour certains modules (GNU/Linux, Docker, Réseau), des machines virtuelles dédiées peuvent être mises à disposition par l'enseignant pendant la durée du cours.

{{< callout type="important" title="Charte d'utilisation des serveurs de cours" >}}
En utilisant les serveurs mis à disposition pour le cours, vous vous engagez à :

- Ne pas utiliser ces serveurs en dehors du cadre pédagogique sans l'accord exprès de l'enseignant.
- Ne pas détourner l'usage des serveurs à des fins illégales ou non autorisées.
- Ne **jamais** transmettre la clé SSH ni les identifiants fournis à un tiers.
- Respecter les machines attribuées aux autres étudiants (sauf dans le cadre d'un travail de groupe autorisé).

Tout abus entraînera la révocation immédiate des accès.
{{< /callout >}}

Les informations de connexion (nom d'hôte, clé SSH dédiée et identifiants) sont communiquées directement en début de séance. Une fois votre clé enregistrée avec les bonnes permissions (`chmod 600 student_key`), la connexion s'effectue typiquement avec :

```bash
ssh -i student_key student@<votre-serveur>
```
