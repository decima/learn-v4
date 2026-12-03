---
title: "2 — Images et Containers"
subtitle: "De la conteneurisation maritime à Linux (cgroups, LXC), Docker, nommage d'images et commandes"
type: "1_course"
level: 1
weight: 2
---

## The Box that changed the world

### Voici un iPhone

*(pour la suite, on l'appellera **Patrick**)*

{{< figure src="images/03_image_et_containers_06.png" width="45%" align="center" >}}

---

### Patrick vient de la petite usine de Foxconn située en Chine 🇨🇳

Dans la ville de Zhengzhou, dans la région de Henan.

{{< figure src="images/03_image_et_containers_07.png" width="75%" align="center" >}}

{{< figure src="images/03_image_et_containers_08.png" width="75%" align="center" >}}

Pour la culture, Foxconn, c'est 350 000 employés vivant et travaillant sur un petit terrain de 10 km², environ 1 400 terrains de football ⚽.

**Fabriqué dans cette usine, Patrick est destiné au stock du magasin de New York 🍎, aux États-Unis 🇺🇸.**

---

{{< figure src="images/03_image_et_containers_09.png" width="75%" align="center" >}}

### Patrick quitte donc la maternité en direction de l'aéroport de Zhengzhou

- ~10M d'habitants
- Existe depuis 260 avant J.C.

---

### Et voilà que Patrick s'envole pour Qingdao

*(ou Tsingtao, comme la bière 🍺, qui vient de cet endroit, 2ème bière chinoise, mais 1ère en export)*

{{< figure src="images/03_image_et_containers_10.png" width="75%" align="center" >}}

{{< figure src="images/03_image_et_containers_11.png" width="75%" align="center" >}}

Qingdao avec son petit port, classé seulement 7ème en termes de ports les plus actifs du monde, pour ~9M d'habitants.

---

### Patrick est chargé dans un bateau

Prêt à traverser le Pacifique, en direction du port de Hueneme, entre San Francisco et San Diego.

{{< figure src="images/03_image_et_containers_12.png" width="80%" align="center" >}}

---

### Enfin, Patrick embarque dans un train

Pour traverser les États-Unis, et arrive 30 heures plus tard en Pennsylvanie, à Carlisle : l'entrepôt East-coast d'Apple, à 40h de route en voiture.

{{< figure src="images/03_image_et_containers_13.png" width="80%" align="center" >}}

---

### À partir d'ici, Patrick continue son chemin en camion

Jusqu'au petit Apple Store de la 5th Avenue à New York.

{{< figure src="images/03_image_et_containers_14.png" width="75%" align="center" >}}

{{< figure src="images/03_image_et_containers_15.png" width="75%" align="center" >}}

---

### … tout ça pour finir dans les mains d'un bobo-hipster écologiste 😭

<details>
<summary><strong>Récap' du trajet</strong></summary>

- Camion
- Avion
- Bateau
- Train
- Camion

> Ce n'est qu'un des 10 000 trajets qu'il aurait pu prendre, ce n'est juste qu'une suggestion.

</details>

Maintenant, il faut imaginer que Patrick voyage avec ses frères et sœurs vers un magasin ouvert 24/7/365, avec ses 900 employés et ses millions de visiteurs chaque année.

*Donc imaginons maintenant le même trajet si chaque iPhone devait être déchargé à la main à chaque étape.*

---

Le premier conteneur d'expédition a été inventé et breveté en **1956** par l'américain **Malcolm McLean**.

> *Pour la petite histoire, Malcolm McLean avait acheté son premier camion en 1934, et en 1956, il avait la 5ème plus grande entreprise de camionnage de tous les États-Unis.*
>
> *Passer 20 ans à voir des camions charger et décharger des caisses de tout type de tailles l'a inspiré. Il achète ensuite une flotte de vieux pétroliers et commence à faire ses expériences.*

En 1956, charger un navire coûtait **5,86 \$** la tonne. Avec le conteneur, on est passé à **0,16 \$** la tonne.

Le standard défini en 1971 utilise encore les dimensions de **McLean**.

Aujourd'hui, il y a 17 millions de conteneurs en circulation constante, pour 200 millions de trajets par an.

{{< figure src="images/03_image_et_containers_16.png" width="75%" align="center" >}}

La grande question : **Qu'est-ce qui a fait le succès de cette boîte ?**

---

### La standardisation

… et sa facilité de déplacement / chargement / déchargement.

{{< figure src="images/03_image_et_containers_17.png" width="75%" align="center" >}}

---

## IT Time

### Linux Glory 🐧

Qui connaît **Linux** ? Qui l'utilise ?

### Petit rappel d'historique

- **1991** 👶 : un étudiant finlandais du nom de **Linus Torvalds** s'intéresse aux systèmes d'exploitation, et surtout Unix. Son problème ? La distribution d'Unix met plusieurs années à arriver à sa fac, et Unix est restreint au domaine universitaire. Du coup, il développe un nouveau noyau avec les développeurs GNU : **GNU/Linux**.
- **1993** : sortie de Debian 🚀
- **1998** : Oracle migre ses systèmes sous Linux 🤩
- **2001** : IBM offre 1 milliard de dollars au projet Linux 💰
- **2007** : Android 🤖
- **2010** : Microsoft Azure ☁️

Aujourd'hui, Linux est le système d'exploitation le plus utilisé au monde, aussi bien pour les professionnels que les particuliers, et c'est un système open-source.

---

### Retour à 2006 : les `cgroups`

En 2006, des ingénieurs de chez **Google** travaillent sur une fonctionnalité du Kernel Linux : la **conteneurisation de processus**. Mais le projet est vite renommé (2007) en **Control Groups**, à cause du terme *conteneur* déjà utilisé dans le kernel Linux.

Les **cgroups** sont là pour limiter, compter et isoler l'utilisation des ressources. Ils offrent essentiellement 5 fonctionnalités :

- **Limiter les ressources** : limiter la mémoire, le processeur, le disque, le réseau…
- **Prioriser** : les groupes peuvent obtenir une plus grande part de ressource processeur ou de bande passante.
- **Comptabiliser** : permet de mesurer la quantité de ressources consommées.
- **Isoler** : séparation par espace de nommage (*namespaces*) pour les groupes, afin qu'ils ne puissent pas voir les processus des autres, les connexions réseau ou les fichiers.
- **Contrôler** : permet le gel d'un groupe de processus, leur vérification et leur redémarrage.

---

### LXC en 2008

Le projet **Linux Container (LXC)** est un système de virtualisation basé sur **cgroups** qui offre la possibilité de créer des **conteneurs**. Un conteneur est un ensemble de fichiers et de processus qui sont restreints dans un **cgroup**.

On cloisonne ainsi des processus sans ajouter la lourdeur d'une machine virtuelle.

---

### Machines virtuelles vs Conteneurs

{{< figure src="images/03_image_et_containers_18.png" width="80%" align="center" >}}

{{< figure src="images/03_image_et_containers_19.png" width="80%" align="center" >}}

---

### Docker

Entre 2008 et 2013, les conteneurs sont un métier de niche, et en **2013**, avec la sortie de **Docker**, c'est l'explosion de leur usage.

Basé à l'origine sur LXC (*puis remplacé par leur bibliothèque interne*), Docker offre une solution complète de conteneurisation :

- Un écosystème d'applications prêtes à l'emploi (**Docker Hub**)
- Le moteur de conteneurisation (**Docker Engine**)
- Des solutions d'orchestration (**Docker Compose** et **Swarm**)

{{< figure src="images/03_image_et_containers_20.png" width="60%" align="center" >}}

Docker est donc un système de virtualisation au niveau du système d'exploitation. Ce premier cours porte sur 2 concepts : **les images et les containers**.

---

## Images et containers

Une **image** Docker est **un modèle** utilisé pour créer des **containers**. Elle contient toutes les instructions pour instancier un conteneur.

C'est cette image qui va être chargée dans un **registry** ([hub.docker.com](https://hub.docker.com/) ou autre) et c'est cette partie qui est facilement transportable et déployable.

{{< figure src="images/03_image_et_containers_21.png" width="65%" align="center" >}}

> **Mise en pratique** : [Activité 2 — Lancer des applications Docker](/courses/fr-docker/exercices/2-lancer-applications/)

---

## Les images : convention de nommage

Les images Docker sont nommées selon la règle suivante :

```text
[registry/][org/]image[:tag]
```

- **`registry`** *(facultatif)* : provenance de l'image, serveur d'où elle est originaire (par défaut `hub.docker.com`).
- **`org`** *(facultatif)* : sur le Docker Hub, il s'agit de l'entreprise/utilisateur qui a chargé l'image. S'il n'y en a pas, c'est que soit l'image vient d'un registry privé, soit qu'elle est officielle / assez populaire pour ne plus avoir de préfixe d'organisation (ex: `ubuntu`, `mysql`, `wordpress`…).
- **`image`** : le nom de l'image en lui-même, souvent nommé comme le programme qu'elle fait tourner.
- **`tag`** *(facultatif)* : souvent utilisé pour la **version** de l'image afin de garder un historique. S'il n'est pas précisé, on tourne sur le tag **`latest`** *(attention néanmoins, `latest` n'est pas une déclaration implicite de la dernière version créée mais une déclaration de l'image — **à éviter le plus possible**, privilégier autant que possible les versions nommées)*.

**Quelques exemples d'images nommées :**

```text
mysql                <- toujours 8.0.31 ?
ubuntu:22.04
decima/notion-slider:0.8.0
docker.elastic.co/elasticsearch/elasticsearch:8.5.3-amd64
```

---

## Les commandes Docker

Toutes les commandes Docker (exceptions mises à part comme `pull`, `push` et `login`) fonctionnent de la même manière :

```bash
docker <namespace> <action>
```

Dans les namespaces vus dans l'[Activité 2](/courses/fr-docker/exercices/2-lancer-applications/) :

- `container`
- `image`
- `network`
- `volume`

Mais il y en a **22** !

Pour voir toutes les actions possibles dans un namespace, vous pouvez utiliser la commande :

```bash
docker <namespace> --help
```

Et pour voir ce que l'action fait :

```bash
docker <namespace> <action> --help
```
