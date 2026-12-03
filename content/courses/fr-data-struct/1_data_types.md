---
title: "Types de données"
description: "Ce cours introduit les types de données et leur importance en programmation. Il couvre les types primitifs comme les entiers, les flottants, les booléens et les caractères, ainsi que les types composés tels que les tableaux et les enregistrements. Il explore également les structures de données comme les listes, les arbres et les graphes, en mettant l'accent sur leur rôle dans la résolution algorithmique de problèmes."
type: "1_course"
level: 1
weight: 20
slides: true
cover: "images/data_types_cover.jpg"
---

{{< hide-on-slides >}}
{{< hide-on-print >}}
{{< credits >}}
Photo de <a href="https://unsplash.com/fr/@evitka?utm_content=creditCopyText&utm_medium=referral&utm_source=unsplash">E. Vitka</a> sur <a href="https://unsplash.com/fr/photos/un-lapin-en-peluche-blanc-assis-sur-un-banc-vert-5tbFWFbM72A?utm_content=creditCopyText&utm_medium=referral&utm_source=unsplash">Unsplash</a>
{{< /credits >}}
{{< /hide-on-print >}}
{{< /hide-on-slides >}}

## Qu'est-ce qu'un programme ?

{{< columns >}}
{{< column width="67%" >}}
Un programme est une suite d'instructions qui spécifie étape par étape, de manière non ambiguë, des représentations de
données et des calculs. Les instructions sont destinées à manipuler les données lors de l'exécution du programme.

{{< callout type="important" title="Algorithms + Data structures = Programs" >}}
[Niklaus Wirth](https://en.wikipedia.org/wiki/Niklaus_Wirth) - 1976
{{< /callout >}}
{{< /column >}}

{{< column width="33%" >}}
![Niklaus Wirth](images/nwirth.png)

{{< small-text >}}
**Niklaus Wirth** - 1934-2024  
Professeur d'informatique suisse, inventeur de plusieurs langages de programmation comme le Pascal, le Modula-2 et
l'Oberon.
{{< /small-text >}}
{{< /column >}}
{{< /columns >}}

---

## Algorithmes

**Un algorithme est une suite finie et non-ambiguë d'opérations ou d'instructions permettant de résoudre un problème**

- Provient du nom du mathématicien persan Al-Khawarizmi (±820), le père de l'algèbre
- Un problème algorithmique est souvent formulé comme la transformation d'un ensemble de valeurs, d'entrée, en un nouvel
  ensemble de valeurs, de sortie

{{< reveal >}}
**Quelques exemples ?**

- **Une recette de cuisine ( ingrédients -> plat préparé )**
- **La recherche dans un dictionnaire ( mot -> définition )**
{{< /reveal >}}

---

## Les structures de données

Différentes structures de données existent pour des données différentes ou répondant à des contraintes algorithmiques
différentes :

{{< columns >}}
{{< column width="33%" reveal="true" >}}
Structures finies :

- constantes,
- **variables**,
- **enregistrements**/**structures composées finies** (ligne d'un tableau);
{{< /column >}}

{{< column width="33%" reveal="true" >}}
Structures indexées :

- **tableaux** (sur `[0..n-1]`),
- tableaux multidimensionnels (e.g. tableaux bidimensionnels : sur `[0..n-1, 0..m-1]` ; sinon, tableaux de tableaux :
  sur `[0..n-1][0..m-1]`),
- tableaux associatifs (maps / dictionnaires),
- vecteurs ;
{{< /column >}}

{{< column width="34%" reveal="true" >}}
Structures récursives :

- **listes**
- **arbres**,
- **graphes**.
{{< /column >}}
{{< /columns >}}

---

## Types de données

Un **type de données** est un ensemble de valeurs et d'opérations définies sur ces valeurs. Il permet de décrire la
nature
des données manipulées dans un programme. Les types de données sont essentiels pour la programmation, car ils
définissent comment les données sont stockées, manipulées et interprétées par le programme.

{{< columns >}}
{{< column width="67%" reveal="true" >}}
### Types de données primitifs

- **Integer** (`int`) : Représentent des nombres entiers, par exemple `1`, `2`, `-3`.
- **Float** (`float`) : Représentent des nombres réels avec une partie décimale, par exemple `3.14`, `-0.001`.
- **Bool** (`bool`) : Représentent des valeurs de vérité, soit vrai (`true`) soit faux (`false`).
- **Char** (`char`) : Représentent un caractère unique, par exemple `'a'`, `'Z'`, `'3'`.
- **String** (`[]char`) : Représentent une chaîne de caractères (un tableau de caractères), par exemple `"Bonjour"`.
{{< /column >}}

{{< column width="33%" >}}
```
type Age int
type Pi float
type IsStudent bool
type Initial char
type Greeting []char
```
{{< /column >}}
{{< /columns >}}

---

### Attention aux nombres flottants (`float`)

{{< callout type="caution" title="Piège classique : IEEE 754" >}}
En représentation binaire (norme **IEEE 754**), certains nombres décimaux ne peuvent pas être stockés de façon exacte :

```js
0.1 + 0.2        // 0.30000000000000004
0.1 + 0.2 === 0.3 // false
```

Pour manipuler des **montants financiers** (ex. `857,65 €`), on évite `float` et on privilégie un **entier en centimes** (`85765`).
{{< /callout >}}

---

## Types de données composés

Les types de données composés sont des structures qui regroupent plusieurs valeurs ou types de données. Ils permettent
de
créer des structures plus complexes et de modéliser des données de manière plus efficace.

{{< columns >}}
{{< column width="67%" >}}
### Tableaux

Un tableau est une collection d'éléments de même type, organisés de manière contiguë en mémoire. Les éléments sont
indexés, ce qui permet un accès rapide à chaque élément.
{{< /column >}}

{{< column width="33%" >}}
```
type Ages []int
```
{{< /column >}}
{{< /columns >}}

{{< columns >}}
{{< column width="33%" >}}
```
type Person struct {
    Name      []char
    Age       int
    IsStudent bool
}
```
{{< /column >}}

{{< column width="67%" >}}
### Enregistrements

Un enregistrement est une structure qui regroupe plusieurs champs de types différents. Chaque champ a un nom et un type
de données associé. Les enregistrements sont utilisés pour représenter des objets complexes.
{{< /column >}}
{{< /columns >}}

---

## Qu'est-ce qui motive la définition d'une structure d'une forme ou d'une autre ?

{{< reveal >}}
- La donnée en **entrée**
- La donnée **attendue en sortie**
- Le **traitement** même de la donnée
{{< /reveal >}}
