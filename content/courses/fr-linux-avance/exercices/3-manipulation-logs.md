---
title: "Activité 3 — Manipulation de logs"
subtitle: "Collecter, filtrer, agréger et visualiser des logs applicatifs et système"
type: "2_exercise"
level: 3
weight: 30
---

## Modalités de l’activité 3

L’activité 3 est à faire en solo (ou binome au choix)
Chaque serveur (M1 à M9) sera réparti par personne.  ☠️ **les applications de collection de log peuvent se montrer gourmandes, pensez à vérifier que vous ne remplissez pas le serveur avec la commande **`df -h`**.**

{{< callout type="warning" title="Attention" >}}
**Le travail est à rendre pour la séance d’après, le **{'type': 'datetime', 'time_zone': 'Europe/Paris', 'start_date': '2024-02-18', 'start_time': '02:17', 'date_format': 'YYYY/MM/DD'}** et sera noté**
{{< /callout >}}

<details>
<summary>Rendu attendu</summary>

Un projet git (dans lequel je suis invité : `decima`) qui contiendra :

- Un **README** avec :
  - les réponses aux questions

{{< callout type="note" title="Info" >}}
**Les questions sont indiquées par des blocs bleu.**
{{< /callout >}}

  - Comment utiliser le contenu du repository
- Tous les **docker-compose** créés pour le projet (rangés par partie)
- Tout autre **document indiqué** lors du déroulé du TP
- Date de rendu limite : le {'type': 'datetime', 'time_zone': 'Europe/Paris', 'start_date': '2024-02-18', 'start_time': '02:17', 'date_format': 'YYYY/MM/DD'}
- **Attention : merci de communiquer les mots de passes définis au prof si vous souhaitez qu’il corrige vos travaux.**

</details>

## Partie 1 - Loki

La configuration `loki` a été fournie sur le serveur. Lancez la stack prometheus puis Loki et configurez-la. (en cas de besoin, voici la même stack mais sur git )

{{< callout type="note" title="Note" >}}
**Questions** :
1. Qu’est ce que Loki ?
1. Quelles sont **les différentes composantes **de la stack** Loki** fournie ?
1. À quoi servent **chacune des composantes** ?
1. Qu’est-ce que Minio ?
1. **Réalisez un schéma** (à mettre dans le dossier partie1 du repo) du flux de données entre le moment où un log est écrit dans docker jusqu’au moment où il est visible dans grafana.
1. À quoi sert le service **gateway** ?
{{< /callout >}}

## Partie 2 - Logs

L’image docker `decima/logapp:latest` est un programme si simule des logs d’un site e-commerce sur la sortie standard.

{{< callout type="note" title="Note" >}}
**Créez la configuration docker-compose pour ce projet (à rendre)**
1. L’application a une structure de logs plutôt constante, quels champs sont contenus dans les logs ? Quelle données représentent-il?
1. Qu’est-ce qui doit être configuré du coté de la stack loki pour récolter les logs ?
1. Dans l’onglet “explorer”, quelle requête permet d’avoir :
  1. le volume de logs par couleur
  1. Filtrer les resultats pour un utilisateur
1. Créer un dashboard qui contiendra la part de paiements en succès et en échec

{{< figure src="../images/08_activite3_logs_09.png" width="80%" align="center" >}}
{{< /callout >}}

## Partie 3 - Elasticsearch

Reprenez ce TP, en utilisant Elasticsearch cette fois, et non Loki.

{{< callout type="note" title="Note" >}}
**Il est recommandé de terminer la partie 2 puis d’arrêter prometheus/grafana/loki avant de passer à la partie Elasticsearch.**
{{< /callout >}}

### 1. Mise en place d’Elasticsearch et Kibana

- [Run Elasticsearch locally | Elasticsearch Guide [8.6] | Elastic](https://www.elastic.co/guide/en/elasticsearch/reference/current/run-elasticsearch-locally.html)
Lancer la stack Elasticsearch en suivant le docker-compose suivant:

{{< callout type="note" title="Note" >}}
Questions :
1. qu’est-ce qu’elasticsearch ?
1. À quoi sert elasticsearch ?
1. Qu’est ce que Kibana ? Sur quel port accéder à Kibana ?
1. Qu’est-ce qu’un index Elasticsearch ?
1. Qu’est-ce que Lucene ? Quel est son rapport avec Elasticsearch ?
{{< /callout >}}

### 2. Filebeat

Mettre en place filebeat pour qu’il extrait les logs de docker et les transforme en json avant de les envoyer dans elasticsearch.

Vous devrez utiliser docker pour mettre en place les logs.

{{< callout type="note" title="Note" >}}
**N’oubliez pas de commiter la configuration filebeat qui permet de récupérer tous les logs de Docker automatiquement dans Elasticsearch**
1. Qu’est-ce que Filebeat ?
1. Quels autres “beats” existent ?
{{< /callout >}}

### 3. Dashboard

**Le dashboard suivant contient 6 composants :**

1. Un filtre par user unique id qui permet de filtrer les logs
1. Une courpe de la répartition des évènements par code d’erreur
1. Un graph du nombre de log par niveau
1. un flux de logs
1. Une répartition des 10 produits les plus achetés
1. Un taux de réussite des paiements.

{{< callout type="note" title="Note" >}}
**Réalisez le même dashboard. Le dashboard devra être conservé sur Kibana et un lien vers celui-ci devra être rendu.
Pour plus de sécurité vous pouvez exporter les informations du dashboard via management > stack Management > Kibana > Saved Object et les commit dans le repository**
{{< /callout >}}

{{< figure src="../images/08_activite3_logs_10.png" width="80%" align="center" >}}

## Partie 4 - retour d’expérience

{{< callout type="note" title="Note" >}}
Quel est votre avis sur l’usage de Loki et d’Elasticsearch pour la collecte de logs ?
{{< /callout >}}
