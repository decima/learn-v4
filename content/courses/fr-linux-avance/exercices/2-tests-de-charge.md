---
title: "Activité 2 — Tests de charge"
subtitle: "Simuler de la charge sur un serveur et observer les métriques"
type: "2_exercise"
level: 2
weight: 20
---

## …Previously

Dans le TP précédent, on a mis en place Prometheus et Grafana. Nous avons également déployé cadvisor, l’exporter de containers pour remonter les statistiques d’usage des containers.

Sur les nouveaux les informations d'accès aux serveurs de TP, vous avez maintenant 2 dossiers : `loki` et `prometheus`. Pour le moment on ne s’intéressera pas à `loki`, qui viendra pour l’activité 3.

(si ce n’est pas là, vous pouvez récupérer le projet ici : )

**Relancez Prometheus avec docker.**

## Application

L’objectif de cette partie est de déployer l’image suivante `decima/loadtests:latest`, cette image sert 4 routes sur le port 9000 : `/p1`, `/p2`, `/p3` et `/p4`.

Chacune de ces routes a des spécificités. L’objectif est ici de définir les limites de l’application.

**L’objectif souhaité par le client serait qu’en p95, les requêtes mettent moins de 300ms.**

**L’objectif toléré par le client est qu’en p99, les requêtes mettent moins de 800ms.**

{{< callout type="note" title="Info" >}}
que signifie p95, p99 ? Pourquoi ne pas utiliser les moyennes de temps ?
{{< /callout >}}

Le client n’a pas de connaissances techniques, et donc sa seule contrainte est le temps de réponse. Mais il existe d’autres contraintes.

{{< callout type="note" title="Info" >}}
Quelles sont les autres contraintes que celles de temps sur le système ?
{{< /callout >}}

{{< callout type="note" title="Note" >}}
**L’objectif du TP sera de définir les limites du système pour chacune des routes.**
{{< /callout >}}

## AB

On va installer la commande `ab` pour la suite du TP.

{{< callout type="note" title="Info" >}}
A quoi sert cette commande ?
{{< /callout >}}

<details>
<summary>Instructions pour l’installer</summary>

```json
apt-get install apache2-utils
```

Vous pouvez également trouver une image docker 😃

</details>

## Plan de test

Voici un exemple de plan de test :

| Route | Nombre de connexion simultanées | Nombre de requêtes | P95 | P99 | Observations |
| --- | --- | --- | --- | --- | --- |
| /p1 | 10 | 10 |  |  |  |
| /p2 | 100 | 1000 |  |  |  |

{{< callout type="note" title="Info" >}}
En fonction des autres contraintes définies, ajouter les autres valeurs qu’on souhaite connaitre.
{{< /callout >}}

Une fois le plan de test initial défini, lancez les tests et récupérez les résultats qui vous intéressent.

{{< callout type="note" title="Info" >}}
**Quelles sont donc les limites pour chacune des routes ? que pouvons-nous en déduire ?**
{{< /callout >}}
