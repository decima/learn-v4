---
title: "2 — Rappel : Les systèmes d'exploitation et Linux"
subtitle: "Histoire des OS, noyau Linux, distributions, commandes, permissions et arborescence"
type: "1_course"
level: 1
weight: 2
---

Dans les slides suivantes, on va parler **histoire**, **architecture** et **commandes de base**.

---

## Un peu d’histoire

---

### 1968 - Unix Glory

En 1968, on voit la naissance d'un bébé chez *Bell Labs AT&T* : Unix.

Qui connait Bell Labs ? et AT&T ?

Unix qu'est-ce que c'est ?

---

Unix est un système d'exploitation multitâche et multi-utilisateur.

AT&T n'ayant **pas le droit **de vendre autre chose que des équipements** téléphoniques/télégraphiques**, Bell labs décide de distribuer le code source de son système aux universités.

En 1977, avec la version 6 d'UNIX, l'université Berkeley de Californie décide de modifier le système et en fait son propre système : BSD (Berkeley Software Distribution).

En 1991, BSD se décline en plusieurs versions notamment FreeBSD.

{{< callout type="note" title="Note" >}}
Savez-vous quel système d’exploitation **actuel** est basé sur FreeBSD ?
{{< /callout >}}

<details>
<summary>Réponse</summary>

MacOS

</details>

---

### **Pendant ce temps chez Bill** 🪟

Microsoft a été créée en **1975 **par** Bill Gates **et** Paul Allen **pour fabriquer des programmes en** BASIC **pour l'**Altair 8800**.

En 1981, Microsoft signe un partenariat avec **IBM **pour équiper son premier** Personal Computer **en 1981 d'un système d'exploitation :** MS-DOS**.

MS-DOS équipe toutes les versions Windows 3.1, 95, 98, Millenium.

En 1993, Windows développe en parallèle pour les entreprises son noyau : Windows NT. (NT : *New Technology*).

En 2001, MS DOS est abandonné, arrive Windows XP avec son noyau NT.

Puis Windows Vista, 7, 8, 8.1, 10 et aujourd'hui le 11.

{{< callout type="note" title="Note" >}}
**Aujourd'hui, Microsoft est le second cloud-provider au monde avec des millions de machines qui tournent sous... ?**
{{< /callout >}}

---

### Pendant ce temps en Finlande 🐧

En 1991, un étudiant du nom de **Linus Torvalds** s'intéresse aux systèmes d'exploitation, et est consterné par la licence de distribution d'Unix, réservé uniquement au domaine universitaire.

Il crée alors Linux et le distribue sous licence **GNU GPL** (Licence contaminante).

<details>
<summary>Très vite, il associe aux développeurs de GNU (dérivé de UNIX) et forment ensemble le système GNU/Linux</summary>

- 1993 : Debian, la première distribution basée sur Linux encore utilisée aujourd'hui
- 1998 : Oracle apporte son soutient en migrant sur le système
- 2001 : IBM apporte sur la table 1B$
- 2004 : Ubuntu sort (**LA** distribution Linux Grand Public)
- 2007 : Android 🤖
- 2010 : Microsoft Azure 🌥️️️ ❤️

</details>

---

{{< figure src="images/02_rappel_os_linux_01.jpg" width="80%" align="center" >}}

---

## Operating Systems

Un **système d'exploitation **est le** logiciel **qui gère directement** le matériel **et** les ressources d'un système**, comme le **processeur**, la **mémoire** et le **stockage**. Le système d'exploitation se situe **entre les applications et le matériel** et **établit les connexions** entre tous vos logiciels et les ressources physiques qui effectuent le travail.

---

## Kernel

Le **noyau** Linux est le composant principal d'un système d'exploitation et constitue l'interface centrale entre le hardware et les processus. Il communique entre les deux, en gérant les ressources aussi efficacement que possible.

Le kernel a la **place principale** au sein du système d'exploitation et contrôle toutes les fonctions principales du matériel, qu'il s'agisse d'un téléphone, d'un ordinateur

**Le noyau a 4 tâches :**

- **Gérer les mémoires (MM,VFS)** : Aussi bien vive que morte, gérer les permissions d’accès à la mémoire et connaitre son emplacement
- **Gérer des processus utilisateurs (PM)** : Déterminer quels processus peuvent utiliser le CPU, quand et pendant combien de temps.
- **Piloter les périphériques (DD)** : Agir en tant que médiateur/interprète entre le matériel et les processus.
- **Gérer les appels systèmes (SCI) et la sécurité** : Recevoir les appels des processus utilisateurs.

{{< figure src="images/02_rappel_os_linux_02.png" width="80%" align="center" >}}

{{< figure src="images/02_rappel_os_linux_03.png" width="80%" align="center" caption="Composants majeurs du Kernel 🌱" >}}

---

## Gestion des appels systèmes (SCI)

C’est une interface qui permet aux processus enfants d’interagir avec le Kernel. On en distingue 6 catégories principales :

#### Contrôle de processus

- Créer un processus
- Terminer un processus
- Charger, exécuter
- Lire/modifier des attributs du processus
- Attendre, évènements et signaux
- Allouer et libérer de la mémoire

#### Gestionnaire de fichier

- Créer un fichier, supprimer un fichier
- Ouvrir, fermer
- Lire, écrire, se déplacer dans un fichier
- Lire/modifier des attributs de fichiers

#### Gestionnaire des périphériques

- Demander un périphérique, libérer un périphérique
- Lire, écrire, repositionner
- Obtenir/régler les attributs du dispositif
- Attacher ou détacher logiquement des composants/périphériques

---

#### Gestion des informations

- Lire/modifier de l'ensemble des informations système
- Lire/modifier les métadonnées d'un processus, d'un fichier ou d'un device

#### Communication

- Créer, supprimer un canal de communication
- Envoyer, recevoir des messages
- Transfert d'informations d'état
- Attacher ou détacher des périphériques distants

#### Sécurité

- Lire/modifier les permissions des fichiers

---

{{< figure src="images/02_rappel_os_linux_04.png" width="80%" align="center" >}}

---

## Linux

---

### Structure des dossiers

#### /

Le Root Directory, la racine de tous les dossiers (*l’équivalent de C:/ de Windows* 🤢).

#### /bin

Contient des commandes qui peuvent être utilisées à la fois par l'administrateur système et par les utilisateurs, mais qui sont **nécessaires** lorsque aucun autre système de fichiers n'est monté (par exemple, en mode single-user). Il peut également contenir des commandes qui sont utilisées indirectement par des scripts.

#### /boot

Contient tous les fichiers utilisés par le bootloader, le séquenceur de démarrage.

Le bootloader est lancé par l’EFI/BIOS de la machine et son rôle est de charger le premier programme en RAM et de le lancer.

#### /dev

Contient les fichiers périphériques, des fichiers spéciaux qui représentent les disques durs, claviers, souris, etc.

Tous les fichiers du dossier sont une abstraction des périphériques et de ce fait ne peuvent être ni lus, ni écrit comme des fichiers classiques.

#### /etc

Contient les fichiers de configurations des différents programmes, spécifiques au système.

On retrouve également le fichier de hosts (et tout ce qui est nécéssaire à la configuration réseau), la configuration des utilisateurs et groupes, de comment monter un disque dur.

#### /home

Contient le **home directory** des utilisateurs de la machine. C’est le dossier de démarrage et le dossier principal dédié à l’utilisateur.

---

#### /media (et /mnt)

Des points de montage de média.

/mnt est plutôt dédié à un point temporaire

#### /opt

Contient les applications tierces, un peu moins utilisé sur les serveurs, beaucoup plus en environment de bureau. Par exemple, Chrome est installé dans ce genre de dossiers. La particularité est que chaque application du dossier est totalement contenue dans le dossier /opt.

#### /root

Contient le **home directory** de root.

#### /sbin (system binaries)

Uitlitaires utilisés pour l’administration du système et autres commandes dédiées à **l’utilisateur root**.

#### /srv

Un répertoire dédié au stockage des données des différents services.

#### /tmp

Dossier de stockage temporaire. les fichiers stockés dedans ne doivent pas être considérés comme présents lors d’un second lancement d’un programme.

#### /usr (**User System Resources)**

Le dossier contient toutes les ressources dédiées à l’utilisateur.

- /usr/bin : les commandes des utilisateurs
- /usr/include : les fichiers inclus
- /usr/lib : bibliothèques dédiées à la programmation
- /usr/local : utilisé par l'administrateur système pour l'installation locale de logiciels. Il doit être protégé contre l'écrasement lors de la mise à jour du logiciel système. Peut être utilisée pour les programmes et les données qui peuvent être partagés par un groupe d'hôtes, mais qui ne se trouvent pas dans /usr.
- /usr/sbin : Commandes du système non essentielles
- /usr/share : Donnée propre à l’architecture, on y retrouve le manuel linux par exemple

#### /var

Le répertoire /var stocke les fichiers variables générés par le système, notamment les fichiers journaux, les caches et les fichiers spool.

- /log : Emplacement des fichiers des fichiers journaux (logs)

---

## Commandes

### Une commande c'est quoi ?

Une commande est une instruction exécutée par le système.

Cette instruction va lancer un programme.

#### Syntaxe

```text
$ CMD [--OPTS[=...]] [ARGS...]

```

- `CMD` : le programme que l'on veut exécuter
- `OPT` : les options de la commande
- `CMD` : les arguments de la commande
Une analogie avec la programmation :

```text
function CMD(ARG1, ARG2, OPTS

...)

```

---

#### Syntaxe

```text
$ CMD [--OPTS[=...]] [ARGS...]

```

Par exemple :

<details>
<summary>Une commande pour lister tous les fichiers dans un dossier</summary>

```text
ls -a -l /home

```

Commande : `ls`, arguments : `/home`, options : `a`, `l`

</details>

<details>
<summary>Une commande pour copier un dossier</summary>

```text
cp -R folder1 folder2

```

Commande : `cp`, arguments : `folder1`, `folder2`, options : `R`

</details>

---

### Les arguments

- Un argument est une valeur simple
- **L'ordre des arguments est important !**

```text
cp source destination
```

Ici, la commande `cp` permet de copier un fichier `source` vers une `destination`.

### Les options

- L'ordre des options n'est (généralement) pas important
`ls -a -l` ➡ `ls -l -a`
- Les options peuvent être (généralement) groupées
`-a -l` ➡ `-al`
- Les options peuvent être courtes (et donc groupées) ou non réduites
`-v` ➡ `-verbose`
- Peuvent avoir des valeurs
`-format=JSON` / `-f JSON` (dans le 2ème cas, l'ordre devient important)

---

## Les commandes à connaître

Commandes de base

#### `man`

Affiche l’entrée dans le manuel passé en argument

Arguments :

- [la section]
- L’entrée qui nous intéresse.
Exemple d’usage :

- `man ls`
- `man printf` ( = `man 1 printf`)
- `man 3 printf`
- `man man` 🤔

#### `ls`

Affiche la liste des fichiers d'un dossier

Arguments :

- Le(s) dossier(s) à lister, **défaut:** le dossier courant
Options utiles :

- `-a`: affiche les fichiers masqués
- `-l`: affiche le détail des fichiers (permissions, propriétaire, groupe propriétaire, taille et date)
- `-h`: affiche la taille en mode `human readable`.

#### `cd`

Change le dossier courant

Arguments :

- Le chemin du dossier vers lequel aller, **défaut:** le home directory

#### `cp`

Copie le(s) fichier(s) vers un autre endroit

Arguments :

- Le chemin du fichier à copier
- Le chemin de destination
Options :

- `-r`: Copie de manière récursive les dossiers

#### `pwd`

Affiche le dossier courant

---

#### `mv`

Déplace un(des) fichier(s) (également utilisé pour renommer un fichier)

Arguments :

- Le(s) chemin(s) du(des) fichier(s) à déplacer
- Le chemin de destination (Le dossier de destination si plusieurs fichiers sont à déplacer)

#### `rm`

Supprime un(des) fichier(s)

Arguments :

- Le(s) chemin(s) de(s) fichier(s) à supprimer
Options :

- `-r`: supprime de manière récursive les dossiers
- `-f`: force la suppression sans demander confirmation

#### `mkdir`

Créé un(des) dossier(s)

Arguments :

- Le(s) dossier(s) (ou chemin(s)) à créer
Options :

- `-p`: Créé les dossiers parents

#### `touch`

Change l'horodatage du(des) fichier(s). Est souvent utiliser pour créer un(des) fichiers

Arguments :

- Liste de(s) fichier(s) à mettre à jour/créer

#### `chmod`

Change la permission du(des) fichier(s)

Arguments :

- Règle de permission
- Le(s) dossier(s) (ou chemin(s)) à modifier
Options :

- `-R`: De manière récursive

#### `chown`

Change la propriété du(des) fichier(s)

Arguments :

- le propriétaire[:le groupe]
- le fichier
Options :

- `-R`: De manière récursive
Exemple :

```text
drwxrwxr-x 4 henri administrateurs 4,0K janv. 23 19:04 a
```

Le user c'est Henri, le groupe c'est administrateurs

<details>
<summary>Permissions :</summary>

3 niveaux : `Read` - `Write` - `eXecute`

3 personnes : propriétaire, le groupe et le reste.

Règles par masque :

- 1 : `x`
- 2 : `w`
- 4 : `r`
On définit le masque par l'addition des valeurs.

**Par exemple :**

<details>
<summary>777</summary>

7 : utilisateur, 7 : groupe, 7 : public => `rwx rwx rwx`
Tout le monde peut tout faire avec le fichier

</details>

<details>
<summary>744</summary>

7 : utilisateur, 4 : groupe, 4 : public => `rwx r-- r--`
Le Owner peut tout faire, les autres peuvent uniquement lire le fichier

</details>

<details>
<summary>321</summary>

3 : utilisateur, 2 : groupe, 1 : public => `wx -w- --x` (boîte de dépôt du groupe)

</details>

<details>
<summary>Rendu</summary>

```text
total 24K
drwxrwxr-x 4 henri henri 4,0K janv. 23 19:04 a
-rw-rw-r-- 1 henri henri    2 janv. 24 15:56 a.txt
drwxrwxr-x 4 henri henri 4,0K janv. 23 19:04 b
-rw-rw-r-- 1 henri henri    2 janv. 24 15:56 b.txt
d--------- 5 henri henri 4,0K janv. 26 23:44 F
drwx------ 2 henri henri 4,0K janv. 24 23:43 out

```

</details>

</details>

---

## Les commandes à connaître

Commandes sur les sessions et la machine

#### `sudo`

Permet d'exécuter une commande en tant qu'administrateur.

Arguments :

- La commande a exécuter
Options :

- `-s`: Permet de verrouiller la commande sudo

#### `halt`

Permet d'éteindre un ordinateur.

#### `reboot`

Permet de programmer un redémarrage.

#### `ssh`

Permet d'établir une connexion en utilisant le protocole **ssh**

Arguments :

- `utilisateur@adresseMachine` : le nom de l'utilisateur et l'adresse de la machine sur laquelle se connecter

#### `exit`

Quitter une connexion ssh.

---

## Les commandes à connaître

Commandes sur le texte

#### `wc`

Affiche le nombre de lignes, de mots et de caractères dans le fichier

Arguments :

- Le(s) fichier(s) pour le(s)quel(s) on souhaite connaître ces informations (si plusieurs fichiers sont précisés, le total est renvoyé)

#### `cat`, `more` or `less`

- `cat` concatène le(s) fichier(s) passés en paramètre et renvoie le résultat
- `more` affiche le contenu d'un (ou plusieurs) fichier(s) en permettant de scroller
- `less` is more
Arguments :

- Le(s) fichier(s) à afficher

#### `head` & `tail`

Permet d'afficher les premières ou dernières lignes d'un fichier

Arguments :

- Le(s) fichier(s) à afficher
Option(s) :

- `-n 10`: Le nombre de lignes à afficher (ici 10)
- `-f`: Forcer la mise à jour du résultat si le fichier change

---

## Éditeurs de texte

Les 3 éditeurs en lignes de commande les plus connus :

- nano : Éditeur de texte simple en lignes de commande
  - `^X` : quitter
  - `^W` : rechercher
  - `Alt + U` : copier
  - [et quelques autres](https://www.nano-editor.org/dist/latest/cheatsheet.html)
--
- vim : Éditeur de texte avancé en lignes de commande
  - `i` : taper du texte
  - `echap` : repasser en mode commande
  - `:w` : sauvegarder
  - `:q` : quitter
  - `:wq` ou `:x` ou `ZZ` : sauvegarder et quitter
  - [et plein d'autres](https://devhints.io/vim)
--
- emacs : Éditeur de texte avancé en lignes de commande avec possibilité d'avoir un GUI
  - `^X + ^C` : quitter
  - `Alt + W` : copier
  - `Ctrl + Y` : coller
  - [et plein d'autres](https://www.gnu.org/software/emacs/refcards/pdf/refcard.pdf)
