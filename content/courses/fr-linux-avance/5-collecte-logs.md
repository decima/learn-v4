---
title: "5 — Collecte, stockage et traitement des logs"
subtitle: "Journalisation Linux, centralisation et stack ELK / Loki"
type: "1_course"
level: 3
weight: 5
---

## Log 🪵

Historiquement, on utilisait une buchette de bois attachée à une corde pour mesurer la vitesse du bateau. cette information était consignée dans un journal, le **logbook **et permettait de garder un** historique** des différentes informations remontées.

Ce journal de bord/ logbook est un journal où sont consignés tous les **enregistrement **des** événements importants** de la gestion, de l'exploitation et de la navigation du navire.

En informatique, on retrouve le même concept, d’**historisation des évènements.**

À quoi ça sert ?

---

## À quoi ça sert ?

L’objectif de ces logs est de comprendre **ce qu’il s’est passé**.

Leur objectif :

- Savoir quand un évènement s’est produit
- Savoir ce qui s’est produit
- Comprendre pourquoi ça s’est produit.
Pour pouvoir apporter une vraie valeur ajoutée, le log doit contenir les informations suivantes :

- Une date d’évènement
  - Indispensable pour remettre le log dans son contexte
- Un niveau de criticité
  - Qui indique la priorité du log
- Un message intelligible (human-readable)
  - La description de l’évènement
- Un contexte
  - Pour remettre le log dans son contexte

---

## Niveaux de criticité

Tels que définis dans la [RFC 5424](https://datatracker.ietf.org/doc/html/rfc5424)

- **Emergency**: system is unusable
- **Alert**: action must be taken immediately
- **Critical**: critical conditions
- **Error**: error conditions
- **Warning**: warning conditions
- **Notice**: normal but significant condition
- **Informational**: informational messages
- **Debug**: debug-level messages
Comment définir les niveaux ? C’est en fonction du code en lui-même.

---

## Contexte

L’objectif du contexte est de permettre de retracer un log, quelles sont les informations qu’on peut mettre dedans ?

- L’utilisateur/la session qui a fait le log
- Le domaine sur lequel porte le log
- Toute autre info utile
Attention néanmoins, plus il y a de contexte, plus les logs sont volumineux, et donc plus ça coute cher à stocker 💸
