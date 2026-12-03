---
title: "Listes, arbres et graphes"
type: "1_course"
level: 3
weight: 40
slides: true
cover: "images/tree_cover.jpg"
---

{{< hide-on-slides >}}
{{< hide-on-print >}}
{{< credits >}}
Photo de <a href="https://unsplash.com/fr/@murrrchalla?utm_content=creditCopyText&utm_medium=referral&utm_source=unsplash">Marina Shatskih</a> sur <a href="https://unsplash.com/fr/photos/ours-brun-en-peluche-sur-une-surface-en-beton-kBo2MFJz2QU?utm_content=creditCopyText&utm_medium=referral&utm_source=unsplash">Unsplash</a>
{{< /credits >}}
{{< /hide-on-print >}}
{{< /hide-on-slides >}}

On peut caractériser les structures de données selon plusieurs critères :

Linéaire / Non-linéaire : Les éléments se suivent-ils en séquence ?

Ordonnée / Non-ordonnée : L'ordre des éléments a-t-il une importance ?

Homogène / Non-homogène : Tous les éléments sont-ils du même type ?

---

## Complexité

Pour comparer l'efficacité des opérations sur ces structures, nous utiliserons la notation Big O (ex: O(1), O(n), O(log
n)), qui mesure comment le temps d'exécution ou l'espace mémoire augmente avec la quantité de données.

![big O comparison](images/bigO.png "comparaison des complexités")

C'est ce qu'on appelle : **la complexité d'un algorithme**

---

{{< columns >}}
{{< column width="50%" >}}
### O(1)

```js
function getFirstElement(array) {
    return array[0]; // Accès direct au premier élément
}
```
{{< /column >}}

{{< column width="50%" >}}
### O(n)

```js
function findElement(array, target) {
    for (let i = 0; i < array.length; i++) {
        if (array[i] === target) {
            return i; // Parcours de tous les éléments
        }
    }
    return -1; // Élément non trouvé
}
```
{{< /column >}}
{{< /columns >}}

{{< hide-on-slides >}}
### O(log n)

La recherche dichotomique (`binarySearch`) exige impérativement un **tableau trié** en entrée (sinon le résultat est incorrect).

```js
function binarySearch(sortedArray, target) {
    let left = 0;
    let right = sortedArray.length - 1;

    while (left <= right) {
        const mid = Math.floor((left + right) / 2);
        if (sortedArray[mid] === target) {
            return mid; // Élément trouvé
        } else if (sortedArray[mid] < target) {
            left = mid + 1; // Recherche dans la moitié droite
        } else {
            right = mid - 1; // Recherche dans la moitié gauche
        }
    }
    return -1; // Élément non trouvé
}
```

### O(n^2)

```js
function bubbleSort(array) {
    const n = array.length;
    for (let i = 0; i < n - 1; i++) {
        for (let j = 0; j < n - i - 1; j++) {
            if (array[j] > array[j + 1]) {
                [array[j], array[j + 1]] = [array[j + 1], array[j]];
            }
        }
    }
    return array; // Tableau trié
}
```

### O(2^n)

```js
function fibonacci(n) {
    if (n <= 1) {
        return n; // Cas de base
    }
    return fibonacci(n - 1) + fibonacci(n - 2); // Appels récursifs
}
```
{{< /hide-on-slides >}}

---

## Les Structures Linéaires

{{< callout type="note" >}}
Dans une structure linéaire, les éléments sont organisés les uns à la suite des autres.
{{< /callout >}}

Ce sont les deux manières les plus fondamentales de représenter une séquence.

---

### Le Tableau

Principe : Un bloc de mémoire contigu.

Avantage : Accès ultra-rapide à un élément par son index : O(1).

Inconvénient : L'ajout ou la suppression d'un élément au milieu est lent, car il faut décaler tous les autres : O(n).

---

### La Liste Chaînée

Principe : Une liste linéaire et ordonnée. Chaque élément, ou "nœud", contient une information et une référence (un "
pointeur")
vers l'élément suivant. La liste possède une "tête" (le premier nœud) et le dernier nœud pointe vers une
valeur nulle, indiquant la fin. On sait donc ce qui suit, mais pas ce qui précède.

**Comment ça marche ?**

```go
// Structure d'un nœud (notez le pointeur *Node vers le suivant)
type Node struct {
    Value any
    Next  *Node
}

type LinkedList struct {
    Head *Node
}
```

**Avantage** : L'ajout ou la suppression d'un élément (si l'on sait où) est très rapide, il suffit de changer les
pointeurs : O(1).

**Inconvénient** : L'accès à un élément au milieu est lent, car il faut parcourir la liste depuis la tête : O(n).

![img.png](images/linkedlist.png)

---

## Piles et Files (Stacks & Queues)

Ce sont des **Types Abstraits de Données (TAD / ADT)** : des « règles du jeu » sur les opérations autorisées, qui peuvent être implémentées en interne avec des tableaux ou des listes chaînées.

---

### La Pile (Stack)

{{< columns >}}
{{< column width="67%" >}}
Une pile est une structure de données **linéaire** et **ordonnée**.

La particularité de la pile est sa structure **LIFO** (Last In, First Out).

Exemple de la vie de tous les jours :

- La pile d'assiettes
- Une pile de t-shirts
- Une pile de journaux
- Une boîte aux lettres

Cas d'usages en programmation :

- Garder un historique et être capable de revenir en arrière facilement.
{{< /column >}}

{{< column width="33%" >}}
![Pile LIFO](images/lifo.png)
{{< /column >}}
{{< /columns >}}

---

### La File d'attente (Queue)

{{< columns >}}
{{< column width="67%" >}}
Une file d'attente est une structure de données **linéaire** et **ordonnée**.

Beaucoup plus souvent utilisée on appelle cette file une liste de type **FIFO** (First-In First-Out).

Exemple de la vie de tous les jours :

- La queue à la caisse

Cas d'usages en programmation :

- Une file d'attente avant traitement
{{< /column >}}

{{< column width="33%" >}}
![File FIFO](images/fifo.png)
{{< /column >}}
{{< /columns >}}

---

## Tables de hachage (HashMap / Dictionnaire)

Une **table de hachage** (aussi appelée *HashMap*, *map* en Go, *dict* en Python, tableau associatif en PHP) associe des **clés uniques** à des **valeurs**.

**Principe** : une **fonction de hachage** transforme la clé en un index numérique dans un tableau interne, ce qui permet de retrouver la valeur presque instantanément sans parcourir toute la collection.

{{< columns >}}
{{< column width="67%" >}}
- **Avantage** : accès, insertion et suppression en **O(1)** en moyenne.
- **Inconvénient** : pas d'ordre garanti (sauf variante dédiée), gestion des **collisions** (deux clés donnant le même hash) et surcoût mémoire.
- **Cas d'usage** : caches (Redis), indexation, compteurs de fréquences, objets JSON.
{{< /column >}}

{{< column width="33%" >}}
```go
scores := map[string]int{
    "Alice": 42,
    "Bob":   37,
}
// Accès direct en O(1) moyen
aliceScore := scores["Alice"]
```
{{< /column >}}
{{< /columns >}}

---

## Arbres

{{< columns >}}
{{< column width="50%" >}}
Un arbre est une structure hiérarchique de nœuds. Chaque nœud est lié aux autres nœuds et peut avoir plusieurs
enfants.

Il existe un nœud **ROOT** (racine), et chaque nœud sans enfant est appelé **LEAF** (feuille).

Exemples :

- Hiérarchie en entreprise

Dans un arbre, il y a toujours une notion de **hiérarchie**.

Exemples d'usage :

- Systèmes de fichiers
- Bases de données hiérarchiques
{{< /column >}}

{{< column width="50%" >}}
![img.png](images/tree.png)
{{< /column >}}
{{< /columns >}}

```go
type TreeNode struct {
    Value    any
    Children []*TreeNode
}

type Tree struct {
    Root *TreeNode
}
```

---

### **Cas Particulier : Les Arbres Binaires**

Un arbre binaire est un arbre dont chaque nœud ne peut pas avoir plus de 2 enfants (gauche / droite).

On parle d'arbre binaire **strict** quand chaque nœud possède exactement **0 ou 2 enfants**.
Dans un **Arbre Binaire de Recherche (ABR / BST)**, les valeurs plus petites sont à gauche et les plus grandes à droite, ce qui permet une recherche en **O(log n)** s'il est équilibré.

---

## Graphes

{{< columns >}}
{{< column width="33%" >}}
![Graph](images/graph.png)
{{< /column >}}

{{< column width="67%" >}}
Un graphe est un ensemble de nœuds (Nodes) reliés les uns les autres par des arêtes (edges).

Un graphe, c'est donc 2 ensembles de **sommets** et d'**arêtes**. Ces arêtes sont forcément reliées à 2 sommets de
l'ensemble des sommets.

**Un arbre** est un graphe **connexe** (un chemin existe entre toute paire de sommets) et **acyclique** (aucun cycle, donc exactement `n - 1` arêtes pour `n` sommets).

Exemples d'usage :

- Réseaux sociaux
- Réseaux de transport
- Cartographie
{{< /column >}}
{{< /columns >}}

---

{{< columns >}}
{{< column width="50%" >}}
### Graphe Orienté

On peut définir un sens dans les arêtes du graphe. Dès lors, le graphe devient un graphe Orienté.

![Graphe orienté](images/graph_with_directions.png)
{{< /column >}}

{{< column width="50%" >}}
### Graphe Pondéré

Un graphe dit "Pondéré" est un graphe dont les arêtes ont un poids. Dans le cas d'un graphe orienté 2 arêtes entre 2
nœuds, peuvent ne pas avoir le même poids.

![Graphe pondéré](images/graph_with_weights.png)
{{< /column >}}
{{< /columns >}}

---

{{< columns >}}
{{< column width="33%" >}}
```go
type Edge struct {
    From   *Node
    To     *Node
    Weight int
}
```
{{< /column >}}

{{< column width="33%" >}}
```go
type Node struct {
    Value any
    Edges []*Edge
}
```
{{< /column >}}

{{< column width="34%" >}}
```go
type Graph struct {
    Nodes []*Node
    Edges []*Edge
}
```
{{< /column >}}
{{< /columns >}}

---

## Récapitulatif des complexités (Big O)

| Structure | Accès | Recherche | Insertion (début / fin) | Suppression |
|---|---|---|---|---|
| **Tableau statique** | `O(1)` | `O(n)` | Taille fixe (réalloc. `O(n)`) | `O(n)` |
| **Tableau dynamique** | `O(1)` | `O(n)` | `O(n)` / `O(1)` amorti | `O(n)` |
| **Liste chaînée** | `O(n)` | `O(n)` | `O(1)` (tête) / `O(n)`* | `O(1)` si nœud connu |
| **Pile / File** | `O(n)` | `O(n)` | `O(1)` (Push / Enqueue) | `O(1)` (Pop / Dequeue) |
| **Table de hachage** | `O(1)` moy. | `O(1)` moy. | `O(1)` moy. | `O(1)` moy. |
| **ABR (équilibré)** | `O(log n)` | `O(log n)` | `O(log n)` | `O(log n)` |

{{< small-text >}}
*`O(1)` en fin de liste si la structure conserve également un pointeur vers la queue (`Tail`).
{{< /small-text >}}
