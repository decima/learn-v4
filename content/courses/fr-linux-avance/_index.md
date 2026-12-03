---
title: "GNU/Linux Avancé"
subtitle: "Monitoring Grafana, tests de charge, collecte et traitement des logs (ELK), crontab, fstab et séquence de boot"
courseRoot: true
aliases:
  - /courses/fr-linux/4-linux-avance/
toc: false
hideSectionListing: true
---

Ce module couvre l'administration avancée et l'exploitation de serveurs **GNU/Linux** en production : observabilité et monitoring (**Grafana**), **tests de charge**, centralisation et analyse de **logs** (**ELK**), planification de tâches (**crontab**), montages (**fstab / NFS**) et **séquence de boot**.

{{< callout type="note" title="Pré-requis" >}}
Pour les bases de la ligne de commande, des permissions et de l'arborescence Linux, consultez le module [GNU/Linux & Systèmes (Fondamentaux)](/courses/fr-linux/).
{{< /callout >}}

## Objectifs du module

### 1. Mettre en place des outils de monitoring et d'alerting

- Utilisation d'outils de monitoring CPU, mémoire et débits
- Monitoring de l'activité du pare-feu
- Monitoring de bande passante

### 2. Réaliser des tests de charge

- Tests de charge système
- Tests de charge applicative

### 3. Assurer la maintenance d'un serveur

- Collecte et analyse des logs
- `fstab` (montages persistants / NFS)
- `crontab` (tâches planifiées)
- Séquence de boot Linux

## Déroulé pédagogique

| Séance | Objectifs pédagogiques | Contenus associés |
|---|---|---|
| **Séance 1** | Mettre en place des outils de monitoring et d'alerting | [Présentation du module](/courses/fr-linux-avance/1-presentation/) · [Rappel OS & Linux](/courses/fr-linux-avance/2-rappel-os-linux/) · [Monitoring et outils](/courses/fr-linux-avance/3-monitoring/) · [Activité 1 — Stack Grafana](/courses/fr-linux-avance/exercices/1-grafana/) |
| **Séance 2** | Tests de charge | [Tests de charge](/courses/fr-linux-avance/4-tests-de-charge/) · [Activité 2 — Tests de charge](/courses/fr-linux-avance/exercices/2-tests-de-charge/) |
| **Séance 3** | Maintenance — Logs | [Collecte, stockage et traitement des logs](/courses/fr-linux-avance/5-collecte-logs/) · [Activité 3 — Manipulation de logs](/courses/fr-linux-avance/exercices/3-manipulation-logs/) |
| **Séance 4** | Maintenance — Boot, Cron & Fstab | [Crontab et séquence de boot](/courses/fr-linux-avance/6-crontab-et-boot/) · [Activité 4 — Crontabs et fstab](/courses/fr-linux-avance/exercices/4-crontab-fstab/) |

## Supports de cours

| # | Chapitre | Web |
|---|---|---|
| 1 | Présentation du module GNU/Linux Avancé | [Lire](/courses/fr-linux-avance/1-presentation/) |
| 2 | Rappel — Les systèmes d'exploitation et Linux | [Lire](/courses/fr-linux-avance/2-rappel-os-linux/) |
| 3 | Monitoring et outils | [Lire](/courses/fr-linux-avance/3-monitoring/) |
| 4 | Tests de charge | [Lire](/courses/fr-linux-avance/4-tests-de-charge/) |
| 5 | Collecte, stockage et traitement des logs | [Lire](/courses/fr-linux-avance/5-collecte-logs/) |
| 6 | Crontab et séquence de boot | [Lire](/courses/fr-linux-avance/6-crontab-et-boot/) |

## Activités pratiques

| # | Activité | Web |
|---|---|---|
| 1 | Activité 1 — Mise en place de la stack Grafana | [Ouvrir](/courses/fr-linux-avance/exercices/1-grafana/) |
| 2 | Activité 2 — Tests de charge | [Ouvrir](/courses/fr-linux-avance/exercices/2-tests-de-charge/) |
| 3 | Activité 3 — Manipulation de logs (Stack ELK) | [Ouvrir](/courses/fr-linux-avance/exercices/3-manipulation-logs/) |
| 4 | Activité 4 — Crontabs et fstab | [Ouvrir](/courses/fr-linux-avance/exercices/4-crontab-fstab/) |

## Modalités d'évaluation

- **QCM** sur les séances 1 à 3
- **Projet Stack ELK** ([Activité 3 — Manipulation de logs](/courses/fr-linux-avance/exercices/3-manipulation-logs/)) en groupe de 2 ou 3

## Ressources

- [Grafana Metrics | Unify metrics across multiple systems](https://grafana.com/metrics/)
- [Grafana — The open observability platform](https://grafana.com/)
- [Graylog](https://www.graylog.org/)
- [How To Set Up a Firewall with UFW on Ubuntu — DigitalOcean](https://www.digitalocean.com/community/tutorials/how-to-set-up-a-firewall-with-ufw-on-ubuntu-20-04)
- [ELK Stack Tutorial: What is Kibana, Logstash & Elasticsearch?](https://www.guru99.com/elk-stack-tutorial.html)
- [Crontab.guru — The cron schedule expression editor](https://crontab.guru/)
