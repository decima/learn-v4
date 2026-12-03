---
title: "1 — Introduction aux systèmes d'exploitation"
subtitle: "Rôle d'un OS, grandes familles et histoire de l'informatique jusqu'à GNU/Linux"
type: "1_course"
level: 1
weight: 1
slides: true

---

## Questions d'ouverture

Avant de plonger dans la technique :

- **Pourquoi sensibiliser les développeurs aux systèmes d'exploitation ?**
- **Qu'est-ce qu'un système d'exploitation ?**
- **Quels systèmes d'exploitation connaissez-vous ?**

---

## Un système d'exploitation, c'est quoi ?

En informatique, un **système d'exploitation** (souvent appelé **OS** — de l'anglais *Operating System*) est un ensemble de programmes qui dirige l'utilisation des ressources matérielles d'un ordinateur par les logiciels applicatifs.

Il arbitre et orchestre les demandes des applications pour toutes les ressources de la machine :

- **Ressources de stockage** : mémoire vive (RAM) et disques (SSD / HDD) 💾
- **Ressources de calcul** : processeur (CPU) et carte graphique (GPU) 🧠
- **Ressources de communication** : périphériques (clavier, souris, écran, imprimante…) 🖱️⌨️
- **Ressources réseau** : cartes réseau, Wi-Fi, sockets TCP/IP 🌍

---

## Les grandes familles de systèmes d'exploitation

| Famille | Exemples notables | Usages principaux |
|---|---|---|
| **Windows** | Windows 10, Windows 11, Windows Server | Bureautique, gaming, postes d'entreprise |
| **Apple (famille BSD/Darwin)** | macOS, iOS, iPadOS | Postes de développement, créatifs, mobile |
| **GNU/Linux** | Debian, Ubuntu, Fedora, Arch Linux, RHEL, CentOS, openSUSE, Gentoo, Alpine | Serveurs, cloud, conteneurs, embarqué, développement |
| **Android (noyau Linux)** | Android, AOSP | Smartphones, tablettes, TV, objets connectés |
| **BSD & Unix** | FreeBSD, OpenBSD, Solaris | Serveurs, routeurs, pare-feu, stockage |

---

## Pourquoi étudier les systèmes ?

- Parce que vous allez travailler et déployer vos applications sur ces systèmes (en particulier GNU/Linux) 🧑‍💼
- Parce que l'ouverture d'esprit technique est essentielle 🧠
- Parce que **connaître son outil, c'est savoir mieux l'utiliser** 💡

---

## Un peu d'histoire

### 1948 — L'arrivée du transistor

L'invention du **transistor** en 1948 chez **Bell Labs** marque le véritable point de départ de l'informatique moderne. Un transistor est un interrupteur contrôlé électroniquement, sans aucune pièce mécanique.

Les premières machines lisent des cartes perforées et exécutent un seul programme à la fois : on est encore loin des systèmes d'exploitation modernes.

---

### Années 1960 — La limite des cartes perforées

Sous l'effet de la **loi de Moore**, la puissance de calcul croît exponentiellement. Il devient indispensable de disposer d'un logiciel capable de gérer une file d'attente de programmes et d'orchestrer le partage du matériel : c'est la naissance des premiers **systèmes d'exploitation**.

---

### 1969 — La naissance d'Unix

Chez **Bell Labs (AT&T)** naît **Unix**, un système d'exploitation **multitâche** et **multi-utilisateur**.

AT&T n'étant pas autorisée à commercialiser des logiciels hors télécommunications, Bell Labs distribue le code source d'Unix aux universités :

- En **1977**, l'université de Berkeley (Californie) modifie Unix et crée **BSD** (*Berkeley Software Distribution*).
- En **1993**, BSD donne naissance à **FreeBSD**.
- Le système **macOS** d'Apple s'appuie sur cet héritage BSD/Darwin 🍎.

---

### Pendant ce temps, chez Microsoft

- **1975** : Bill Gates et Paul Allen fondent Microsoft pour écrire un interpréteur BASIC pour l'Altair 8800.
- **1981** : partenariat avec **IBM** pour équiper son *Personal Computer* (PC) avec **MS-DOS**, qui servira de base à Windows 3.1, 95, 98 et Millenium.
- **1993** : développement en parallèle d'un nouveau noyau professionnel : **Windows NT** (*New Technology*).
- **2001** : abandon définitif de MS-DOS avec **Windows XP**, suivi de Vista, 7, 8, 10 et 11.
- Aujourd'hui, Microsoft est l'un des plus grands fournisseurs cloud au monde (Azure)… dont la majorité des machines virtuelles tournent sous **Linux** !

---

### Pendant ce temps, en Finlande 🐧

En **1991**, un étudiant finlandais, **Linus Torvalds**, développe un noyau libre inspiré d'Unix et le publie sous licence **GNU GPL**.

Il l'associe rapidement aux outils du projet **GNU** (initié par Richard Stallman) pour former le système **GNU/Linux** :

- **1993** : naissance de **Debian**, l'une des distributions communautaires les plus influentes encore aujourd'hui.
- **1998** : Oracle apporte son soutien en portant sa base de données sur Linux.
- **2001** : IBM investit 1 milliard de dollars dans l'écosystème Linux.
- **2004** : sortie d'**Ubuntu**, qui démocratise Linux auprès du grand public.
- **2007** : lancement d'**Android**, basé sur le noyau Linux 🤖.
- **2010+** : explosion du cloud (AWS, GCP, Azure) et des conteneurs (Docker, Kubernetes), tous propulsés par Linux.

{{< callout type="note" title="Anecdote historique" >}}
> « Linux is a cancer that attaches itself in an intellectual property sense to everything it touches. »
> — *Steve Ballmer, PDG de Microsoft (2001)*

Aujourd'hui, Microsoft est l'un des principaux contributeurs à l'open source et intègre directement un noyau Linux dans Windows via **WSL 2** ! **Linux est le système d'exploitation le plus utilisé au monde** (serveurs, cloud, smartphones, supercalculateurs, embarqué).
{{< /callout >}}
