---
title: "4 — Arborescence, répertoires et chemins"
subtitle: "Répertoires spéciaux et chemins relatifs, absolus et canoniques"
type: "1_course"
level: 4
weight: 4
---

## Les répertoires spéciaux sous Unix/Linux

- **Dossier courant** (*Current Working Directory*) : `.` (ou `./`)
- **Dossier parent** (*Parent Directory*) : `..`
- **Racine du système** (*Root Directory*) : `/` (aucun dossier parent au-dessus)
- **Dossier personnel** (*Home Directory*) : `~` (`/home/<utilisateur>`, ou `/root` pour `root`)

## Chemins relatif, absolu et canonique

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

- **Depuis `/home/henri` vers `/var/www`** :
  - Canonique : `/var/www`
  - Relatif : `../../var/www`
  - Absolu (non canonique) : `/var/logs/../www`
- **Depuis `/var/www/public` vers `/home/henri`** :
  - Canonique : `/home/henri` (ou `~`)
  - Relatif : `../../../home/henri`
- **Depuis `/home` vers `/home/henri`** :
  - Canonique : `/home/henri` (ou `~`)
  - Relatif : `henri` ou `./henri`
