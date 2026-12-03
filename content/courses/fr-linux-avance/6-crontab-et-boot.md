---
title: "6 — Crontab et séquence de boot"
subtitle: "Planification de tâches (cron), montage de disques (fstab) et séquence de démarrage Linux"
type: "1_course"
level: 3
weight: 6
---

## Crontab

Crontab est un outil qui permet de lancer des applications de façon régulière, pratique pour un serveur pour y lancer des scripts de sauvegardes, etc.

La syntaxe d’un fichier crontab est la suivante :

```bash
# .---------------- minute (0 - 59)
# |  .------------- Heure (0 - 23)
# |  |  .---------- Jour du mois (1 - 31)
# |  |  |  .------- mois de l'année (1 - 12) OU jan,feb,mar,apr ...
# |  |  |  |  .---- Jour de la semaine (0 - 6) (Sunday=0 ou 7) OU sun,mon,tue,wed,thu,fri,sat
# |  |  |  |  |
# *  *  *  *  *  COMMANDE_A_LANCER
```

---

## Séquence de boot

La séquence de boot est l’ordre représente les différentes étapes de démarrage d’un système linux, avant que la fenêtre de connexion apparaisse.

{{< figure src="images/09_crontab_boot_11.png" width="80%" align="center" >}}

---

### Le BIOS (Basic Input/Output system)

Système élémentaire d'entrée/sortie.

C'est un ensemble de fonctions contenu dans **la mémoire morte **(ROM) de la** carte mère **d'un ordinateur lui permettant d'effectuer des** opérations élémentaires** lors de sa mise sous tension.

- Exécute des opérations de vérification de l'intégrité du système.
- Cherche, charge et exécute le programme d'amorçage.
  - Il cherche le programme d'amorçage sur un disque dur, une disquette, un CD-Rom ou une clé USB.
  - Une fois le programme d'amorçage trouvé et chargé en mémoire, le BIOS lui donne le contrôle.

{{< callout type="note" title="Note" >}}
**le BIOS exécute la MBR.**
{{< /callout >}}

---

### **MBR (Master Boot Record)**

La zone amorce.

C'est le **premier secteur adressable **d'un disque dur. Le plus souvent appelé /dev/hda ou /dev/sda. La taille de cette zone est de** 512 bits au maximum**.

Elle contient :

- **le programme d'amorçage** se trouve dans les 446 premier bits.
- **la table des partitions** (les 4 partitions primaires) du disque dur sur les 64 bits suivants.
- **vérification de la validité du MBR** dans les 2 derniers bits.
Il contient une **routine d'amorçage **dont le but est de** charger le système d'exploitation** (ou le « boot loader »/chargeur d'amorçage s'il existe - GRUB ou LiLo) présent sur la partition active.

{{< callout type="note" title="Note" >}}
**le MBR exécute le programme d’amorçage GRUB.**
{{< /callout >}}

---

### GRUB (Grand Unified Bootloader)

Un programme d'amorçage de micro-ordinateur.

Lorsque le micro-ordinateur héberge plusieurs systèmes (on parle alors de **multi-amorçage**), il permet à l'utilisateur de **choisir quel système démarrer**. Si vous avez plus d'un noyau installé sur votre système, il est possible de sélectionner celui que vous voulez exécuter. Il connaît le système de fichiers (ext3, ext4, Btrfs, etc.) utilisé sur le système.

{{< callout type="note" title="Note" >}}
**GRUB charge et exécute le** **noyau** **sélectionné et l'image initrd (image d'un système minimal initialisé au démarrage du système = Initial Ram Disk).**
{{< /callout >}}

---

### Le Noyau

Monte **le système de fichiers racine **(« root »). Relie une partition ou un périphérique à un répertoire, répertoire par lequel les données présentes sur la partition ou le périphérique sont accessibles.** Le noyau charge et exécute le programme /sbin/init**.

- Comme le programme init est le premier programme a être exécuté par le noyau Linux, il porte le **PID 1** (ID de processus).
- Le initrd permet ainsi d'avoir un système minimal pouvant ensuite charger le système de fichier principal ou bien des systèmes sans disques.

---

### Init

Il consulte le fichier /etc/inittab pour décider **quel niveau d'exécution démarrer**.

**Les niveaux d'exécution sont :**

- 0: Arrêt
- 1: Mode mono-utilisateur
- 2-5: Mode multi-utilisateur complet avec serveur graphique si installé
- 6: Redémarrage
Init identifie le niveau d'exécution.

Au démarrage du système il va démarrer sur tous les programmes associés au mode (par défaut 2)

---

### Runlevel

Ce sont les programmes du niveau d'exécution sur lequel votre système fonctionne qui sont chargés à partir du répertoire représentant le niveau d'exécution du système.Les répertoires des niveaux d’exécution sont :

- Run level 0 – /etc/rc0.d/
- Run level 1 – /etc/rc1.d/
- Run level 2 – /etc/rc2.d/
- Run level 3 – /etc/rc3.d/
- Run level 4 – /etc/rc4.d/
- Run level 5 – /etc/rc5.d/
- Run level 6 – /etc/rc6.d/
Chaque dossier contient tous les programmes qui sont exécutés au démarrage du niveau d’exécution.
