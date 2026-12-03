---
title: "3 — Arborescence, répertoires et chemins"
subtitle: "Comprendre les répertoires spéciaux et distinguer chemins relatifs, absolus et canoniques"
type: "1_course"
level: 3
weight: 3
slides: true

---

## Les 4 répertoires spéciaux

| Nom | Symbole | Description |
|---|---|---|
| **Current Working Directory** | `.` ou `./` | Le dossier courant dans lequel se trouve votre terminal |
| **Parent Directory** | `..` | Le dossier situé immédiatement au-dessus du dossier courant |
| **Root Directory** | `/` | La racine unique de l'arborescence système (aucun parent au-dessus) |
| **Home Directory** | `~` | Le dossier personnel de l'utilisateur courant (`/home/<user>`, ou `/root` pour l'administrateur `root`) |

---


## Chemins relatif, absolu et canonique

Considérons l'arborescence suivante :

```text
/
├── etc
│   ├── nginx
│   ├── php
│   └── ssh
├── home
│   └── henri
└── var
    ├── logs
    └── www
        └── public
```

---


### Définitions

- **Chemin absolu** : commence toujours par la racine `/` (ex. `/var/logs/../www`).
- **Chemin canonique** : chemin absolu simplifié, sans `.`, sans `..` ni liens symboliques non résolus (ex. `/var/www`).
- **Chemin relatif** : exprimé par rapport au dossier courant (ne commence pas par `/`).

---


### Exemples pratiques

#### Cas 1 : depuis `/home/henri` vers `/var/www`

- Chemin **canonique** : `/var/www`
- Chemin **relatif** : `../../var/www`
- Chemin **absolu** (non canonique) : `/var/logs/../www`


---


#### Cas 2 : depuis `/var/www/public` vers `/home/henri`

- Chemin **canonique** : `/home/henri` (ou raccourci shell `~`)
- Chemin **relatif** : `../../../home/henri`


---


#### Cas 3 : depuis `/home` vers `/home/henri`

- Chemin **canonique** : `/home/henri` (ou `~`)
- Chemin **relatif** : `henri` ou `./henri`
