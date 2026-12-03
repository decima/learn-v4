---
title: "3 — Monitoring et outils"
subtitle: "Métriques système, collecte, stockage temps réel et tableaux de bord Grafana / Prometheus"
type: "1_course"
level: 2
weight: 3
---

## Selon vous, le monitoring c’est quoi ? Et à quoi ça sert ?

---

### Avant de parler monitoring il faut comprendre la différence entre **Monitoring **et** Observability**

{{< figure src="images/03_monitoring_05.png" width="80%" align="center" >}}

---

{{< figure src="images/03_monitoring_06.png" width="80%" align="center" >}}

---

Comprendre l'**état de l’infrastructure **et** des systèmes **est** essentiel **pour assurer la** fiabilité **et la** stabilité **des services. Les informations sur l'état et** les performances** des déploiements aident non seulement les équipes à réagir aux problèmes, mais leur donnent également la sécurité nécessaire pour apporter des modifications en toute confiance.

L'un des meilleurs moyens d'obtenir ces informations consiste à utiliser un système de **monitoring **robuste qui** collecte des mesures**, **visualise les données** et **alerte** les personnes lorsque des éléments semblent être défectueux.

Les **métriques**, le **monitoring** et les **alertes** sont tous des concepts interdépendants qui, ensemble, forment la base d'un système de monitoring. Ils ont la capacité de fournir une visibilité sur **la santé des systèmes**, d’aider à **comprendre les tendances d'utilisation** ou de **comportement** et de **comprendre l'impact des modifications** apportées.

Si ces mesures se situent en dehors des attendus, ces systèmes peuvent envoyer **des alertes**, et peuvent ensuite aider à faire **apparaître des informations** pour aider à **identifier les causes possibles.**

---

### Metrics

Les métriques représentent les **mesures brutes **de l'**utilisation **ou du** comportement **des ressources qui peuvent être** observées et collectées** dans l'ensemble des systèmes.

Il peut s'agir de résumés d'utilisation de **bas niveau **fournis par le système d'exploitation, ou de types de données de** niveau supérieur** liés à la fonctionnalité ou au travail spécifique d'une application, comme les demandes traitées par seconde serveurs Web par exemple.

Certaines métriques sont présentées par rapport à une capacité totale, tandis que d'autres sont représentées sous la forme d'un taux qui indique « l'activité » d'une application.

Les métriques **les plus simples **pour commencer sont celles déjà** exposées par le système d'exploitation **pour représenter** l'utilisation des ressources physiques **sous-jacentes. Les données sur** l'espace disque**, la **charge du processeur**, l'**utilisation du swap**, etc. sont déjà disponibles, fournissent une valeur immédiate et peuvent être **transmises à un système de monitoring** sans trop de travail supplémentaire.

De nombreux serveurs Web, serveurs de bases de données et autres logiciels fournissent également leurs propres mesures qui peuvent également être transmises.

Pour d'autres applications, en particulier les vôtres, il faudra peut-être **ajouter du code **ou** des interfaces **pour** exposer les métriques** qui vous intéresse. La collecte et l'exposition de métriques sont appelées l'ajout d'instrumentation à vos services.

---

#### Les métriques sont utiles, car elles donnent un **aperçu du comportement et de la santé des systèmes**, en particulier lorsqu'elles sont **analysées de manière globale**.

Elles représentent la matière première utilisée par les système de monitoring pour construire une **vue globale de l’environnement**, **automatiser les réponses aux changements** et **alerter les êtres humains** en cas de besoin.

Les métriques sont les valeurs de base utilisées pour **comprendre les tendances historiques**, **corréler divers facteurs** et **mesurer les changements** dans les **performances**, la **consommation** ou le **taux d'erreur**.

---

### Monitoring

Alors que les métriques représentent les données du système, le monitoring est le processus de **collecte**, **d'agrégation** et **d'analyse** de ces valeurs pour améliorer la connaissance des **caractéristiques** et du **comportement** des applications. Les données provenant de diverses parties de votre environnement sont collectées dans un système de monitoring qui est responsable du stockage, de l'agrégation, de la visualisation et du lancement de réponses automatisées lorsque les valeurs répondent à des exigences spécifiques.

Les responsabilité du monitoring sont les suivantes :

- **Stocker les données entrantes historisées : **Bien que les valeurs représentant l’**état actuel **soient utiles, il est très souvent plus utile de** visualiser ces chiffres par rapport aux valeurs passées **pour fournir un** contexte **autour** des changements et tendances. **Cela signifie qu'un système de monitoring doit être capable de** gérer des données sur des périodes de temps**, ce qui peut impliquer l'échantillonnage ou l'agrégation de données plus anciennes.
- **Visualisations de données :** Permettre de comprendre l'interaction de variables complexes ou de changements au sein d'un système en jetant un coup d'œil à un affichage est un plus.
- **Organiser et corréler des données diverses :** Par exemple, si une application connaît un pic de taux d'erreurs, un administrateur doit pouvoir utiliser le système de monitoring pour découvrir si cet événement coïncide avec un problème de ressources.
- **Alerter :** Détecter et remonter l’information lorsqu’il y a des anomalies.

---

### Alerting

L'alerting est le composant réactif d'un système de monitoring qui exécute des actions en fonction de changements sur les métriques.

Les définitions d'alertes sont composées de deux composants :

- Une **condition** ou un seuil basé sur des métriques ;
- Une **action** à effectuer lorsque les valeurs se situent en dehors des conditions acceptables.

---

### Les informations importantes à suivre

#### Métriques basées sur la machine

En bas de la hiérarchie des métriques primitives se trouvent les indicateurs basés sur la machine. Il s'agirait de tout élément impliqué dans l'évaluation de la **santé **ou des** performances **d'une machine** individuelle**, sans tenir compte pour le moment de ses piles d'applications et de ses services. Ceux-ci sont principalement composés de l'utilisation ou des performances du système d'exploitation ou du matériel, comme :

- CPU
- Mémoire
- Espace disque
- Processus

#### Métriques d'application

La prochaine catégorie de métriques importantes sont les **métriques d'application**. Il s'agit de mesures concernant les unités de traitement ou de travail qui dépendent des ressources au niveau de la machine, comme les services ou les applications. Les types spécifiques de métriques à examiner dépendent de ce que le service fournit, de ses dépendances et des autres composants avec lesquels il interagit. Les métriques à ce niveau sont des indicateurs de la santé, des performances ou de la charge d'une application :

- Taux d'erreur et de réussite
- Échecs et redémarrages de service
- Performances et latence des réponses
- L'utilisation des ressources
Ces indicateurs aident à déterminer si une application fonctionne correctement et avec efficacité.

#### Métriques de réseau et de connectivité

Pour la plupart des types d'infrastructures, les indicateurs de réseau et de connectivité constituent un autre ensemble de données à explorer. Ce sont des indicateurs importants de la disponibilité vers l'extérieur, mais ils sont également essentiels pour garantir que les services sont accessibles à d'autres machines pour tous les systèmes qui s'étendent sur plus d'une machine.

Les réseaux doivent être vérifiés pour leur exactitude fonctionnelle globale et leur capacité à fournir les performances nécessaires en examinant :

- Connectivité
- Taux d'erreur et perte de paquets
- Latence
- Utilisation de la bande passante
La surveillance de la couche réseau peut aider à améliorer la disponibilité et la réactivité des services internes et externes.

#### Pool de serveurs

Bien que les métriques sur les serveurs individuels soient utiles, à grande échelle, un service est mieux représenté comme la capacité d'un ensemble de machines à effectuer un travail et à répondre de manière adéquate aux demandes.

- Utilisation des ressources mises en commun
- Indicateurs de réglage de mise à l'échelle
- Instances dégradées
La collecte de données résumant l'état des ensembles de serveurs est importante pour comprendre les capacités réelles de votre système à gérer la charge et à répondre aux modifications.

#### Métriques de dépendance externe

- État et disponibilité du service
- Taux de réussite et d'erreur
- Taux de fonctionnement et coûts opérationnels
- Épuisement des ressources

---

## Comment choisir quelles données surveiller ?

Dans un monde idéal : Tout. Mais dans la vraie vie, il existe plusieurs facteurs à prendre en compte :

<details>
<summary>**Ressources disponibles pour le suivi**</summary>

En fonction de vos ressources humaines, de votre infrastructure et de votre budget, Limiter la portée de ce qui est suivi à ce qui peut être mis en œuvre et géré raisonnablement.

</details>

<details>
<summary>**La complexité et le but de votre application**</summary>

La complexité de votre application ou de vos systèmes peut avoir un impact important sur ce que vous choisissez de suivre. Les éléments qui pourraient être critiques pour certains logiciels pourraient ne pas être importants du tout pour d'autres.

</details>

<details>
<summary>**L'environnement de déploiement**</summary>

Bien qu'une surveillance robuste soit la plus importante pour les systèmes de production, les systèmes de pré production et de test bénéficient également de la surveillance, bien qu'il puisse y avoir des différences dans la gravité, la granularité et les métriques globales mesurées.

</details>

<details>
<summary>**La probabilité que la métrique soit utile**</summary>

L'un des facteurs les plus importants affectant si quelque chose est mesuré est son potentiel d'aide à l'avenir. Chaque métrique supplémentaire suivie augmente la complexité du système et consomme des ressources. La nécessité des données peut également changer avec le temps, nécessitant une réévaluation à intervalles réguliers.

</details>

<details>
<summary>**À quel point la stabilité est essentielle**</summary>

En terme simple, la stabilité et la disponibilité peuvent ne pas être des priorités pour certains types de projets personnels ou à un stade précoce.

</details>
