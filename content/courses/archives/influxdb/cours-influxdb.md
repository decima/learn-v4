---
title: "InfluxDB — Bases de données de séries temporelles"
subtitle: "Concepts clés et cas d'usage des TSDB"
type: "1_course"
level: 1
weight: 1
---

{{< figure src="images/influxdb.svg" width="220px" align="center" >}}

**InfluxDB** (créée en 2013) est une base de données de séries temporelles (*Time Series Database*, **TSDB**).

Une TSDB est une base optimisée pour enregistrer et interroger des données associées à un horodatage (`timestamp`).

Très souvent, ces bases de données sont utilisées pour la surveillance de valeurs évoluant dans le temps : la météo, le cours d'une devise, les capteurs IoT ou encore l'usage des ressources (CPU, RAM, réseau) sur un serveur.

### Qui l'utilise ?

Trivago, Indeed, Adobe, Axa, Cisco, eBay, Oracle, PayPal…

## Concepts fondamentaux

### Bucket

Un **bucket** est l'équivalent d'une base de données : c'est un ensemble de mesures associées à une politique de rétention.

> Dans le cadre de la surveillance d'un ordinateur, on pourrait l'appeler `Monitoring`.

### Measurement (Mesure)

Une **mesure** est un ensemble de points se rapportant à une même métrique ou catégorie de données.

> Pour du *monitoring*, on peut prendre comme exemple l'usage de la mémoire : `memory`.

### Point

Un **point** représente un ensemble de champs (*fields*) et d'étiquettes (*tags*) à un instant donné (`timestamp`).

> Pour notre mesure `memory`, on parlera par exemple du point du `7 octobre 2021 à 08:47:21.322`.

### Field (Champ)

Un **champ** est une paire clé/valeur mesurée pour un point d'une mesure donnée. Les champs ne sont pas indexés : ils contiennent les valeurs numériques ou mesurées.

> Notre point `memory` du `7 octobre 2021 à 08:47:21.322` contient :
>
> - `memory_free`: 4 Go
> - `memory_allocated`: 3 Go
> - `memory_used`: 27 Go

### Tag (Étiquette)

Un **tag** représente une métadonnée textuelle indexée associée à un point, permettant de filtrer et regrouper rapidement les séries.

> Notre point `memory` du `7 octobre 2021 à 08:47:21.322` provient du serveur `SERVER_A` : on lui associe donc le tag `hostname="SERVER_A"`.

Pour approfondir : [InfluxDB Key Concepts — Data Elements](https://docs.influxdata.com/influxdb/v2/reference/key-concepts/data-elements/).

## Cas d'usage

Pourquoi utiliser InfluxDB ?

- Lorsque le **temps** est la dimension principale de vos données.
- Lorsqu'on a besoin de stocker à haut débit des données temporalisées (IoT, métriques applicatives, observabilité).
- Pour mesurer et agréger facilement une évolution sur des fenêtres temporelles (*downsampling*, moyennes glissantes, détection d'anomalies).
