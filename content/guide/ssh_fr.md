---
title: "SSH, c'est quoi ?"
weight: 4
---
Le protocole **SSH** (*Secure Shell*) est un protocole de communication et d'échanges réseau **sécurisé** (port TCP `22` par défaut).

Le protocole de connexion impose un **échange de clés de chiffrement** dès l'ouverture de la session. Par la suite, l'ensemble des échanges entre le client et le serveur est intégralement chiffré, ce qui protège les commandes, les fichiers et les identifiants contre l'écoute sur le réseau.

```text
Client SSH (Votre poste)                       Serveur SSH (Machine distante)
  │ ── 1. Connexion TCP (port 22) + négociation ──────────────────────► │
  │ ◄── 2. Clé publique hôte (vérification d'identité) ──────────────── │
  │ ◄──► 3. Échange de clés (Diffie-Hellman) → clé de session chiffrée  │
  │ ── 4. Authentification (clé privée SSH ou mot de passe) ──────────► │
  │ ◄── 5. Accès accordé — tunnel chiffré établi ────────────────────── │
```

## À quoi ça sert ?

On utilise SSH au quotidien en administration système et en développement pour :

- **Se connecter à des machines distantes** et exécuter des commandes dans un shell distant (`ssh user@serveur`).
- **Échanger des fichiers de manière sécurisée** via **SFTP** (*SSH File Transfer Protocol*) ou `scp` / `rsync`.
- **Créer des tunnels chiffrés (port forwarding)** pour accéder de façon sécurisée à un service distant non exposé publiquement (par exemple une base de données PostgreSQL ou Redis écoutant uniquement sur `localhost` sur le serveur).

## Commandes essentielles

```bash
# Générer une paire de clés SSH moderne (Ed25519)
ssh-keygen -t ed25519 -C "prenom.nom@example.com"

# Se connecter à un serveur distant avec une clé spécifique
ssh -i ~/.ssh/ma_cle user@mon-serveur.example.com

# Créer un tunnel local (ex: accéder au port 5432 distant sur localhost:5432)
ssh -L 5432:127.0.0.1:5432 user@mon-serveur.example.com
```

{{< callout type="warning" title="Sécurité de votre clé privée" >}}
Ne partagez **jamais** votre clé privée (`id_ed25519` ou `student_key`). Seule la clé **publique** (`*.pub`) est destinée à être copiée sur les serveurs distants (`~/.ssh/authorized_keys`) ou sur GitHub/GitLab.
{{< /callout >}}
