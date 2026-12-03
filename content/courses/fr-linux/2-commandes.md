---
title: "2 — Commandes essentielles & permissions"
subtitle: "Syntaxe du shell, manipulation de fichiers, droits Unix et éditeurs en ligne de commande"
type: "1_course"
level: 2
weight: 2
slides: true

---

## Une commande, c'est quoi ?

Une **commande** est une instruction interprétée et exécutée par le système (le *shell*), qui lance un programme avec d'éventuelles options et arguments.

---

### Syntaxe générale

```bash
CMD [--OPTS[=...]] [ARGS...]
```

- `CMD` : le programme que l'on souhaite exécuter.
- `OPTS` : les options modifiant le comportement de la commande.
- `ARGS` : les arguments (fichiers, dossiers, valeurs) transmis à la commande.

Analogie avec la programmation :

```js
CMD(ARG1, ARG2, OPTS)
```

Exemples :

```bash
# Lister tous les fichiers en détail dans /home
ls -a -l /home

# Copier récursivement folder1 vers folder2
cp -R folder1 folder2
```

---

### Arguments vs Options

- **Arguments** : valeurs simples dont **l'ordre est important** (`cp source destination` n'est pas équivalent à `cp destination source`).
- **Options** :
  - L'ordre des options n'est généralement pas important : `ls -a -l` équivaut à `ls -l -a`.
  - Les options courtes peuvent être groupées : `-a -l` → `-al`.
  - Une option peut exister en forme courte ou longue : `-v` ↔ `--verbose`.
  - Certaines options prennent une valeur : `--format=JSON` ou `-f JSON`.

---


## Commandes sur les fichiers et dossiers

| Commande | Rôle | Options courantes |
|---|---|---|
| `ls [dossier]` | Liste le contenu d'un dossier (par défaut le dossier courant) | `-a` (fichiers cachés), `-l` (détails), `-h` (tailles lisibles) |
| `cd [chemin]` | Change le répertoire courant (sans argument : retour au *home*) | `cd -` (dossier précédent) |
| `pwd` | Affiche le chemin absolu du répertoire courant | — |
| `cp <src> <dst>` | Copie un ou plusieurs fichiers/dossiers | `-r` / `-R` (copie récursive) |
| `mv <src> <dst>` | Déplace ou renomme un fichier/dossier | — |
| `rm <cible>` | Supprime définitivement un fichier/dossier | `-r` (récursif), `-f` (forcer sans confirmation) |
| `mkdir <dossier>` | Crée un ou plusieurs dossiers | `-p` (crée les dossiers parents manquants) |
| `touch <fichier>` | Met à jour l'horodatage d'un fichier (ou crée un fichier vide) | — |
| `chmod <mode> <cible>` | Modifie les permissions d'un fichier ou dossier | `-R` (récursif) |
| `chown <user[:grp]> <cible>` | Modifie le propriétaire et/ou le groupe | `-R` (récursif) |

---


## Permissions Unix (`chmod` et `chown`)

Sur un système Unix/Linux, chaque fichier possède un propriétaire et un groupe :

```text
drwxrwxr-x 4 henri administrateurs 4,0K janv. 23 19:04 a
```

Ici, le propriétaire est `henri` et le groupe est `administrateurs`.

---


### Les 3 droits et les 3 catégories

- **3 droits** : `r` (*Read* = **4**), `w` (*Write* = **2**), `x` (*eXecute* = **1**).
- **3 catégories** : propriétaire (**u**), groupe (**g**), autres (**o**).

On calcule le masque octal en additionnant les valeurs :

| Masque | Symbolique | Signification |
|---|---|---|
| `777` | `rwxrwxrwx` | Tout le monde peut lire, écrire et exécuter *(à éviter en production !)* |
| `755` | `rwxr-xr-x` | Le propriétaire a tous les droits ; le groupe et les autres peuvent lire et exécuter (standard pour un dossier ou script) |
| `644` | `rw-r--r--` | Le propriétaire peut lire/écrire ; les autres peuvent uniquement lire (standard pour un fichier) |
| `600` | `rw-------` | Seul le propriétaire peut lire et écrire (indispensable pour une clé privée SSH) |
| `321` | `-wx-w---x` | Exemple pédagogique (boîte de dépôt sans lecture) |

Exemple de sortie de `ls -lh` :

```text
total 24K
drwxrwxr-x 4 henri henri 4,0K janv. 23 19:04 a
-rw-rw-r-- 1 henri henri    2 janv. 24 15:56 a.txt
drwx------ 2 henri henri 4,0K janv. 24 23:43 out
```

---


## Commandes sur les sessions et la machine

| Commande | Rôle | Options / Notes |
|---|---|---|
| `sudo <cmd>` | Exécute une commande avec les privilèges administrateur (`root`) | `sudo -i` / `sudo -s` pour ouvrir un shell root |
| `halt` / `poweroff` | Éteint la machine | Nécessite `sudo` |
| `reboot` | Redémarre la machine | Nécessite `sudo` |
| `ssh user@hote` | Établit une connexion sécurisée vers une machine distante | `-i cle` pour préciser une clé privée |
| `exit` | Ferme le shell ou la session SSH courante | Raccourci `Ctrl+D` |

---


## Commandes sur le texte

| Commande | Rôle | Options utiles |
|---|---|---|
| `wc <fichier>` | Compte le nombre de lignes, mots et octets/caractères | `-l` (lignes), `-w` (mots), `-m` (caractères) |
| `cat <fichier>` | Affiche et concatène le contenu d'un ou plusieurs fichiers | — |
| `more` / `less <fichier>` | Affiche un fichier page par page (`less` permet de remonter et rechercher) | `q` pour quitter, `/mot` pour chercher |
| `head` / `tail <fichier>` | Affiche les premières ou dernières lignes d'un fichier | `-n 10` (nombre de lignes), `tail -f` (suivi en temps réel des logs) |

---


## Éditeurs de texte en ligne de commande

Les 3 éditeurs en terminal les plus connus :

- **`nano`** : éditeur simple et accessible pour débuter.
  - `Ctrl+O` : enregistrer
  - `Ctrl+X` : quitter
  - `Ctrl+W` : rechercher
  - [Cheatsheet Nano](https://www.nano-editor.org/dist/latest/cheatsheet.html)
- **`vim`** : éditeur modal puissant, présent sur quasiment tous les serveurs.
  - `i` : passer en mode insertion
  - `Échap` : revenir en mode normal/commande
  - `:w` : sauvegarder · `:q` : quitter · `:wq` (ou `ZZ`) : sauvegarder et quitter · `:q!` : quitter sans sauvegarder
  - [Cheatsheet Vim](https://devhints.io/vim)
- **`emacs`** : éditeur extensible très complet (terminal ou interface graphique).
  - `Ctrl+X` puis `Ctrl+S` : sauvegarder · `Ctrl+X` puis `Ctrl+C` : quitter
  - [Référence Emacs (PDF)](https://www.gnu.org/software/emacs/refcards/pdf/refcard.pdf)
