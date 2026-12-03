---
title: "TP - Types de données"
type: "2_exercise"
level: 1
weight: 10
slides: false
---

### Exercice 1

Répondre aux questions en justifiant chaque réponse :

- Quel type de donnée doit-on utiliser pour définir un `age` ?
- Quel type de donnée doit-on utiliser pour définir un `phoneNumber` ?
- Quel type de donnée doit-on utiliser pour définir un `postalCode` français ?
- Je souhaite stocker le mot `Bonjour`, quel type dois-je utiliser ?

Définir les structures de base pour les types suivants (au choix en **pseudo-code**, en `struct` **Go** ou en **JSON Schema**, en précisant explicitement le nom et le type de chaque champ) :

- `date` (1992-03-15)
- `address` (3 esplanade Augustin Aussedat, Papeteries Image Factory, Cran-Gevrier, 74960 Annecy)
- `time` (15:04:05 GMT)
- `money` (857.65€)
- `iso8601Datetime` ([iso8601](https://www.w3.org/TR/NOTE-datetime) / [rfc3339](https://datatracker.ietf.org/doc/html/rfc3339))
- `rfc3966Phone` ([rfc3966](https://datatracker.ietf.org/doc/html/rfc3966))

{{< callout type="tip" title="Expérience rapide (2 min) — Playground Go ou Console JS (F12)" >}}
Ouvrez votre dossier sur le **[Playground Go (`playground.h91.co`)](https://playground.h91.co)** (`01_tp_types_de_donnees.ipynb`), ou testez ces quelques expressions dans la console JavaScript de votre navigateur (**F12**) :

```js
0.1 + 0.2                              // 0.30000000000000004
0.1 + 0.2 === 0.3                      // false
Number("01000")                        // 1000 (zéro initial perdu !)
Number("0612345678")                   // 612345678
9007199254740991 + 1 === 9007199254740991 + 2  // true (limite MAX_SAFE_INTEGER)
```
{{< /callout >}}

---

### Exercice 2

Vous devez réaliser une application de gestion des livres de la bibliothèque pour permettre aux visiteurs de trouver
rapidement un livre en stock.

Le moteur de recherche devra permettre de trouver un livre par son nom, son auteur, des mots-clés (hashtags ?), ou
encore par son éditeur.

1. Proposez une description des différentes structures de données en jeu dans ce problème.
2. Comment modéliser le fait que la bibliothèque possède **3 exemplaires** d'un même livre, dont 1 actuellement emprunté ?

---

### Exercice 3

On vous demande de réaliser un outil de gestion de congés dans votre entreprise. Quand un employé fait une demande de
congés, elle doit être approuvée par son supérieur hiérarchique et le service RH. Chaque refus de demande doit être
motivé, que ce soit par le supérieur hiérarchique ou les RH.

1. Proposez une description des différentes structures de données en jeu dans ce problème.
2. Comment représenter l'état d'une demande (en attente, validée manager, validée RH, refusée) et le fait que le motif de refus est **optionnel** (présent uniquement en cas de refus) ?

---

### Exercice 4

On vous demande de réaliser un réseau social de type **Instagram** 🏞️ (ou **Facebook** 👴🏼, **~~Twitter~~ X** ou **LinkedIn**).

1. Quelles sont les données importantes à stocker ?
2. Proposez une description des différentes structures de données.

---

### Exercice 5

On vous demande de réaliser un logiciel bancaire de gestion de comptes.

1. Quelles sont les données importantes à stocker ?
2. Proposez une description des différentes structures de données.
3. Quel type utilisez-vous pour les montants, et faut-il stocker uniquement le **solde** ou également un **historique de transactions** ? Justifiez.

---

## Aller plus loin

### Exercice 6

Dans le cadre d'une zone à accès réglementé (par exemple lors d'un grand événement international ou sur un site industriel sécurisé), les employés ne peuvent se rendre sur leur lieu de travail qu'à la condition que leur entreprise leur ait délivré une autorisation nominative enregistrée auprès de la préfecture. Les personnes habitent dans un quartier, et l'entreprise peut se trouver dans un autre quartier.

1. Définissez les différentes données qui vous semblent importantes pour définir un quartier, une entreprise, une personne et une autorisation.
2. Proposez une description des différentes structures de données en jeu dans ce problème.

---

### Exercice 7

Une école souhaite mettre en place une plateforme d'organisation des salles de cours et de suivi d'émargement pour ses promotions. Comme certaines salles ont une capacité limitée, une promotion est parfois répartie dans plusieurs salles pour un même créneau. On souhaite savoir, pour chaque séance d'une matière donnée, dans quelle salle chaque étudiant était présent (sa « présence »).

1. Définissez les différentes données qui vous semblent importantes pour définir un étudiant, une matière, une salle et une présence.
2. Proposez une description des différentes structures de données en jeu dans ce problème.
