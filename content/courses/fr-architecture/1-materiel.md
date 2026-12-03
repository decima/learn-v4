---
title: "1 — Architecture matérielle"
subtitle: "Histoire de l'informatique, architecture de Von Neumann et composants d'un ordinateur"
type: "1_course"
level: 1
weight: 1
---

{{< figure src="images/ordi.jpg" width="70%" align="center" >}}

## Débat ouvert

**Pourquoi a-t-on inventé l'informatique ?**

- Pour **gagner du temps** et automatiser les tâches répétitives.
- Parce que l'Homme est paresseux 😪 — et *un bon développeur est un développeur paresseux* (qui automatise intelligemment) !

## 1. Histoire de l'informatique

### Les précurseurs

{{< figure src="images/abacus.jpg" width="240px" align="center" >}}

- **L'abaque** (Mésopotamie, 2700–2300 av. J.-C.) : premier outil de calcul connu, ancêtre du boulier.
- **Les calculateurs analogiques** : utilisent des grandeurs physiques continues (engrenages, mécanique, hydraulique, électricité) pour modéliser un phénomène. Le plus ancien connu est la **machine d'Anticythère** (87 av. J.-C.), un mécanisme grec permettant de prédire les éclipses.

{{< figure src="images/anticythere.jpg" width="200px" align="center" >}}

- **Les calculateurs mécaniques** : en **1642**, **Blaise Pascal** invente la **Pascaline**, capable d'effectuer des opérations arithmétiques mécaniquement.

{{< columns >}}
{{< column width="45%" >}}
{{< figure src="images/bpascal.jpg" width="90%" >}}
{{< /column >}}
{{< column width="55%" >}}
{{< figure src="images/pascaline.jpg" width="95%" >}}
{{< /column >}}
{{< /columns >}}

{{< callout type="important" >}}
**La principale marque d'un ordinateur est sa programmabilité** : sa capacité à émuler toute autre machine à calculer simplement en changeant la séquence d'instructions exécutées.
{{< /callout >}}

### Premières machines programmables

Au XVIIIe siècle, la **carte perforée** apparaît dans les automates et les métiers à tisser (notamment **Jacquard**).

En **1834**, **Charles Babbage** conçoit la *machine analytique* en s'inspirant des cartes perforées pour fournir instructions et données. **Ada Lovelace** écrit les premiers algorithmes destinés à cette machine et devient ainsi la première programmeuse de l'histoire.

{{< columns >}}
{{< column width="48%" >}}
{{< figure src="images/ada.jpg" width="85%" >}}
{{< /column >}}
{{< column width="52%" >}}
{{< figure src="images/PunchedCardsAnalyticalEngine.jpg" width="95%" >}}
{{< /column >}}
{{< /columns >}}

### Essor de l'informatique (XIXe – XXe siècles)

- **1890** : **Herman Hollerith** remporte l'appel d'offres du recensement américain grâce à ses tabulatrices à cartes perforées (2× plus rapides) et fonde *The Tabulating Machine Company* (1896), qui devient en 1911 la **CTR** (*Computing-Tabulating-Recording Company*).

{{< columns >}}
{{< column width="45%" >}}
{{< figure src="images/hhollerith.jpg" width="80%" >}}
{{< /column >}}
{{< column width="55%" >}}
{{< figure src="images/CTR.png" width="90%" >}}
{{< /column >}}
{{< /columns >}}

- **1919** : **Fredrik Rosing Bull** (Norvège) dépose le brevet d'une trieuse-enregistreuse-additionneuse à cartes perforées.
- **1924** : CTR change de nom et devient **IBM** (*International Business Machines Corporation*).

{{< figure src="images/IBM2446.png" width="45%" align="center" >}}

- **1930–1934** : la société **Bull** (liée aux Papeteries Aussedat) atteint 15 % de parts de marché mondial et devient le principal concurrent d'IBM.

### Première génération (1936–1956)

- **1938–1941** : **Konrad Zuse** construit les premiers ordinateurs électromécaniques binaires (série Z, dont le **Z3** : 4 additions/s).
- **1943** : **Colossus** (Royaume-Uni) pour le déchiffrement des communications chiffrées allemandes.
- **1944** : **Harvard Mark I** (IBM) — 37 m².
- **1945** : **ENIAC** (*Electronic Numerical Integrator and Computer*) — premier grand calculateur entièrement électronique : plus de 30 tonnes, 160 m², 160 kW, 100 000 additions/s.

{{< figure src="images/Eniac.jpg" width="65%" align="center" >}}

#### L'architecture de Von Neumann (1945–1948)

{{< figure src="images/vonNeumann.png" width="65%" align="center" >}}

L'architecture de Von Neumann, encore à la base de nos ordinateurs modernes, s'articule autour de 4 blocs :

1. **Unité Arithmétique et Logique (UAL / ALU)** : exécute les calculs et opérations logiques.
2. **Unité de contrôle** : séquence et décode les instructions.
3. **Mémoire** : stocke à la fois les programmes et les données (mémoire volatile pour l'exécution, mémoire permanente pour le stockage).
4. **Dispositifs d'entrées-sorties (E/S)** : assurent la communication avec le monde extérieur.

#### 1947 — L'invention du transistor

Un **transistor** est un interrupteur contrôlé électriquement, sans aucune pièce mécanique (contrairement au relais électromagnétique). Il remplace les tubes à vide (fragiles, encombrants et gourmands en énergie).

{{< columns >}}
{{< column width="50%" >}}
{{< figure src="images/transistor-relay.jpg" width="95%" >}}
{{< /column >}}
{{< column width="50%" >}}
{{< figure src="images/tube-vs-transistor.png" width="95%" >}}
{{< /column >}}
{{< /columns >}}

À titre de comparaison, un processeur grand public moderne (comme un AMD Ryzen 9 5950X sorti en 2020) embarque près de **19,2 milliards de transistors** dans quelques centimètres carrés !

{{< figure src="images/ryzen-size.jpg" width="260px" align="center" >}}

### Seconde génération (1957–1965) & circuit intégré

- **1956** : premier disque dur par IBM (**IBM 350** : 50 plateaux de 24 pouces pour **5 Mo**, à ~10 000 $/Mo) et apparition de **Fortran**.
- **1958** : **Bull** produit l'un des premiers ordinateurs multitâches et multiprocesseurs.
- **1959** : **Jack Kilby** (Texas Instruments, prix Nobel de physique 2000) invente le **circuit intégré (CI)** sur semi-conducteur.
- **1960** : **DEC** lance le **PDP-1**, pionnier des mini-ordinateurs (100 000 opérations/s).

{{< columns >}}
{{< column width="45%" >}}
{{< figure src="images/PDP-1.jpg" width="70%" >}}
{{< /column >}}
{{< column width="55%" >}}
{{< figure src="images/ic.jpg" width="75%" >}}
{{< /column >}}
{{< /columns >}}

| Niveau | Signification | Année | Transistors | Portes logiques / boîtier |
|---|---|---|---|---|
| **SSI** | Small-Scale Integration | 1964 | 1 à 10 | 1 à 12 |
| **MSI** | Medium-Scale Integration | 1968 | 10 à 500 | 13 à 99 |
| **LSI** | Large-Scale Integration | 1971 | 500 à 20 000 | 100 à 9 999 |
| **VLSI** | Very Large-Scale Integration | 1980 | 20 000 à 1 000 000 | 10 000 à 99 999 |
| **ULSI** | Ultra Large-Scale Integration | 1984 | 1 000 000 et plus | 100 000 et plus |

La **loi de Moore** (1965) énonce de façon empirique le doublement du nombre de transistors sur une puce environ tous les deux ans.

{{< figure src="images/moore.png" width="65%" align="center" >}}

### Troisième et quatrième générations (1963–1990+)

- **1963–1971** : démocratisation des circuits intégrés (ordinateurs de guidage des missions **Apollo**, mini-ordinateurs **PDP-7**, **HP 3000**).

{{< figure src="images/PDP-7.jpg" width="55%" align="center" >}}

- **15 novembre 1971** : **Intel** dévoile le **4004**, premier microprocesseur commercial, suivi du **8080** (1974).
- **1976–1984** : explosion de la micro-informatique personnelle — **Apple I** (1976), **Apple II** (1977), **IBM PC** (1981), **Commodore 64** (1982, 17 à 25 millions d'unités), **Macintosh** (1984, souris et interface graphique).
- **1992** : l'**IBM Simon**, considéré comme le tout premier smartphone.

{{< figure src="images/simon.png" width="220px" align="center" >}}

## 2. Les composants d'un ordinateur

Un ordinateur moderne s'articule autour des composants suivants :

- Carte mère (et BIOS / UEFI)
- Processeur (CPU)
- Mémoire vive (RAM)
- Mémoire de masse (SSD, HDD…)
- Carte graphique (GPU)
- Périphériques d'entrées / sorties
- Alimentation et boîtier

### La carte mère et l'UEFI

La **carte mère** est le circuit imprimé principal qui relie et alimente tous les composants (connecteurs, pile d'horloge, ports d'E/S, mémoire morte ROM contenant le firmware).

{{< figure src="images/cm.jpg" width="65%" align="center" >}}

Le **BIOS** (remplacé par l'**UEFI**, *Unified Extensible Firmware Interface*, depuis 2006) est la couche logicielle bas niveau qui fait le lien entre le matériel (*Hardware*) et le système d'exploitation (*Software*), et qui amorce le démarrage de l'OS.

{{< figure src="images/uefi.png" width="45%" align="center" >}}

### Le processeur (CPU)

Le **CPU** (*Central Processing Unit*) est le cœur de calcul de l'ordinateur. Il exécute les instructions selon le modèle de Von Neumann.

{{< columns >}}
{{< column width="55%" >}}
{{< figure src="images/cpu.png" width="95%" >}}
{{< /column >}}
{{< column width="45%" >}}
{{< figure src="images/intel.jpg" width="85%" >}}
{{< /column >}}
{{< /columns >}}

### La mémoire vive (RAM)

La **RAM** (*Random Access Memory*) est une mémoire **volatile** (effacée hors tension) accessible en lecture/écriture dans n'importe quel ordre à très grande vitesse (de l'ordre de la nanoseconde). Elle contient les programmes et données en cours d'exécution.

{{< figure src="images/ram.jpg" width="55%" align="center" >}}

### La mémoire de masse

La **mémoire de masse** est une mémoire **non volatile** de grande capacité. On distingue 5 grandes technologies encore rencontrées aujourd'hui :

- Les **bandes magnétiques** (archivage froid massif)
- Les **disques durs mécaniques (HDD)**
- Les **SSD** (*Solid-State Drive*, NVMe / SATA)
- Les **disques optiques** (CD / DVD / Blu-ray)
- La **mémoire flash amovible** (clés USB, cartes SD)

{{< figure src="images/mass.jpg" width="55%" align="center" >}}

### La carte graphique (GPU)

Un **GPU** (*Graphics Processing Unit*) est un processeur massivement parallèle conçu pour le calcul d'images (rendu 3D, encodage vidéo) et largement utilisé aujourd'hui pour le **Machine Learning / IA** et le calcul scientifique.

{{< figure src="images/cg.jpg" width="55%" align="center" >}}

### Périphériques d'entrées / sorties

| Périphérique | Entrée | Sortie |
|---|:---:|:---:|
| Imprimante | | X |
| Clavier | X | |
| Scanner | X | |
| Manette de jeu (avec retour haptique) | X | X |
| Souris | X | |
| Micro | X | |
| Écran | | X |
| Enceintes | | X |
| Tablette graphique (avec écran) | X | X |
