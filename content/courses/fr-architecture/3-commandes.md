---
title: "3 — Commandes système & permissions"
subtitle: "Syntaxe du terminal, manipulation de fichiers, droits Unix et éditeurs"
type: "1_course"
level: 3
weight: 3
---

## Syntaxe d'une commande

Une commande exécute un programme avec des options et des arguments :

```bash
CMD [--OPTS[=...]] [ARGS...]
```

- **Arguments** : valeurs transmises au programme dont **l'ordre est important** (`cp source destination`).
- **Options** : modifient le comportement (`-a -l` ou `-al`, forme longue `--verbose`, ou avec valeur `--format=JSON`).

## Commandes de base sur les fichiers

| Commande | Rôle | Options essentielles |
|---|---|---|
| `ls` | Lister le contenu d'un dossier | `-a` (cachés), `-l` (détails), `-h` (tailles lisibles) |
| `cd` | Changer de dossier courant | `cd` (retour `~`), `cd -` (précédent) |
| `pwd` | Afficher le chemin du dossier courant | — |
| `cp` | Copier des fichiers ou dossiers | `-r` / `-R` (récursif) |
| `mv` | Déplacer ou renommer | — |
| `rm` | Supprimer des fichiers ou dossiers | `-r` (récursif), `-f` (forcer) |
| `mkdir` | Créer un ou plusieurs dossiers | `-p` (créer les parents) |
| `touch` | Créer un fichier vide / mettre à jour l'horodatage | — |
| `chmod` | Modifier les permissions | `-R` (récursif) |
| `chown` | Modifier propriétaire et groupe (`user:group`) | `-R` (récursif) |

## Permissions Unix (`rwx` et octal)

Les permissions combinent 3 droits (`r` = 4, `w` = 2, `x` = 1) pour 3 catégories (propriétaire, groupe, autres) :

- `777` → `rwxrwxrwx` (tous droits pour tous — à éviter)
- `755` → `rwxr-xr-x` (dossiers et scripts exécutables)
- `644` → `rw-r--r--` (fichiers classiques)
- `600` → `rw-------` (fichiers privés, clés SSH)

## Sessions, texte et éditeurs

- **Système & réseau** : `sudo`, `ssh user@host`, `exit`, `reboot`, `halt`.
- **Lecture & comptage** : `cat`, `more`, `less`, `head`, `tail -f`, `wc`.
- **Éditeurs terminal** : `nano` (accessible), `vim` (modal et ubiquitaire), `emacs`.

*(Pour le détail complet et les exemples commentés, voir aussi [GNU/Linux — Chapitre 2](/courses/fr-linux/2-commandes/).)*
