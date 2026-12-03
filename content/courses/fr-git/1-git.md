---
title: "Git & GitHub"
subtitle: "Gestion de versions décentralisée"
type: "1_course"
level: 1
weight: 1
---

{{< figure src="images/git.png" width="45%" align="center" >}}

## Git, c'est quoi ?

**Git** est un logiciel de gestion de versions décentralisé.

Il a été créé par **Linus Torvalds** 🐧 en 2005 (en quelques jours seulement) à la suite d'un différend autour de BitKeeper, afin de gérer le développement du noyau Linux.

## Qui s'en sert ?

{{< figure src="images/git-who-use.png" width="80%" align="center" >}}

## Logiciel de gestion de versions (VCS)

En anglais, on parle de **Version Control System** (VCS).

Ses deux concepts principaux sont :

- **Gérer différentes versions d'un code source** : conserver un historique fiable et revenir en arrière à tout moment.
- **Partager son code source** : collaborer efficacement à plusieurs sur un même projet.

```text
Commit 1 (v1.0) ──► Commit 2 (v1.1) ──► Commit 3 (v1.2) ──► Merge (v2.0)
                          │                                      ▲
                          └──► Branche feature (Commit A) ───────┘
```

### Modèle centralisé

Dans un VCS **centralisé** (comme SVN ou CVS), le serveur est le seul maître à bord et tous les utilisateurs récupèrent et envoient leur code directement auprès de lui.

```text
          ┌──────────────────────────────┐
          │ Serveur central (Historique) │
          └───────▲────────▲────────▲────┘
                  │        │        │
            ┌─────▼──┐ ┌───▼────┐ ┌─▼──────┐
            │ Dev A  │ │ Dev B  │ │ Dev C  │ (Copies de travail)
            └────────┘ └────────┘ └────────┘
```

### Modèle décentralisé (distribué)

Dans un VCS **décentralisé** comme Git, chaque client qui récupère le code récupère par la même occasion la totalité de l'historique du dépôt.

```text
          ┌───────────────────────────────────────┐
          │ Dépôt distant (GitHub / GitLab)       │
          └───────▲──────────▲──────────▲─────────┘
                  │          │          │
        ┌─────────▼───┐  ┌───▼─────────┐  ┌───▼─────────┐
        │ Dev A       │◄►│ Dev B       │  │ Dev C       │
        │ (Dépôt + WC)│  │ (Dépôt + WC)│  │ (Dépôt + WC)│
        └─────────────┘  └─────────────┘  └─────────────┘
```

{{< callout type="tip" >}}
C'est la meilleure solution pour se prémunir de la corruption, qu'elle soit accidentelle ou intentionnelle.
{{< /callout >}}

Pour aller plus loin : [Vidéo de la conférence de Linus Torvalds chez Google (2007)](https://www.youtube.com/watch?v=4XpnKHJAok8).

## GitHub

{{< figure src="images/github.png" width="40%" align="center" >}}

### Un peu d'infos sur GitHub

**GitHub** est une plateforme d'hébergement et de gestion de code source créée en 2008 :

- **Git...** : utilise Git pour le versionnement du code.
- **...Hub** : un réseau social pour développeurs — un profil, un flux d'actualités, la possibilité de suivre des projets et des personnes, de proposer des contributions (*Pull Requests*), etc.

#### Le code source

{{< figure src="images/github-project-page.png" width="75%" align="center" >}}

#### Le flux d'actualités

{{< figure src="images/github-timeline.png" width="75%" align="center" >}}

#### Un profil pris au hasard

{{< figure src="images/github-profile.png" width="75%" align="center" >}}

### Les alternatives à GitHub

- **GitLab**
- **Bitbucket**
- **SourceForge** (😱)

### Pourquoi parler de GitHub en particulier ?

{{< callout type="important" >}}
**GitHub est la vitrine de votre code.** C'est la plateforme de référence utilisée par des dizaines de millions de développeurs et d'entreprises dans le monde.
{{< /callout >}}
