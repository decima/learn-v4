---
title: "TP — InfluxDB"
subtitle: "Ingestion et requêtes d'agrégation temporelle sur un jeu de données réel"
type: "2_exercise"
level: 1
weight: 2
---

## Source de données et configuration

Pour exécuter ce TP sur votre propre instance InfluxDB v2 (par exemple via Docker : `docker run -p 8086:8086 influxdb:2`), configurez vos paramètres de connexion :

```text
INFLUX SERVER: http://localhost:8086
TOKEN: <VOTRE_TOKEN_INFLUXDB>
ORGANISATION: students
```

{{< callout type="note" >}}
Un squelette de projet JavaScript est disponible sur GitHub : [school-of-decima/tp-influx-js-skeleton](https://github.com/school-of-decima/tp-influx-js-skeleton).
{{< /callout >}}

Pour les exercices, utilisez un bucket nommé `votre_prenom` et le jeu de données du prix de l'avocat entre le 4 janvier 2015 et le 29 novembre 2020 : [avocado-2020.csv](avocado-2020.csv).

## Exercice 1 — Ingestion des données

Insérez l'ensemble des données du fichier CSV dans votre bucket InfluxDB en veillant à renseigner le `timestamp` au bon format.

Concevez vos *tags* et vos *fields* de manière à pouvoir :

- grouper les informations par **zone géographique** et par **type d'avocat** (`conventional` / `organic`) ;
- effectuer des calculs sur le **prix moyen** ainsi que sur les **volumes totaux vendus**.

## Exercice 2 — Requêtes et agrégations

Pour cet exercice, travaillez sur une plage couvrant l'ensemble du jeu de données (par exemple les 3 000 derniers jours depuis la date la plus récente, ou une plage `start` / `stop` adaptée).

Effectuez les requêtes suivantes :

1. Donner le nombre total de points, tous tags confondus.
2. Donner le nombre de points par type d'avocat.
3. Donner la moyenne pour chaque champ (`average_price`, `total_volume`) par type :

```json
{
  "average_price": { "conventional": 1.1447355361897895, "organic": 1.6151885479087131 },
  "total_volume": { "conventional": 1872976.5379272595, "organic": 63658.555192179745 }
}
```

4. Donner le prix moyen par tranche de 365 jours (fenêtre d'agrégation `aggregateWindow`) :

```text
2013-12-21T00:00:00Z null
2014-12-21T00:00:00Z null
2015-12-21T00:00:00Z 1.3771036862175414
2016-12-20T00:00:00Z 1.3384188034188036
2017-12-20T00:00:00Z 1.5170822942643387
2018-12-20T00:00:00Z 1.3552814088598404
2019-12-20T00:00:00Z 1.4070888888888886
2020-12-19T00:00:00Z 1.2814444444444444
2021-10-03T15:29:00.540159491Z null
```

5. Donner la date, la position géographique et le type d'avocat ayant coûté le plus cher, ainsi que sa valeur :

```text
2016-10-29T22:00:00Z  |  San Francisco  |  organic  |  3.25
```

6. Donner la date et la position géographique de l'avocat de type `conventional` ayant coûté le moins cher, ainsi que sa valeur :

```text
2017-02-04T23:00:00Z  |  Phoenix/Tucson  |  0.46
```
