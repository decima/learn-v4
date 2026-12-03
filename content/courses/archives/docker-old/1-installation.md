---
title: "Installation de Docker & Docker Compose"
subtitle: "Préparer son environnement Linux, macOS ou Windows"
type: "1_course"
level: 1
weight: 1
---

## Installer Docker

### Linux (Ubuntu / Debian) 🐧

Le tutoriel ci-dessous détaille l'installation de **Docker Engine** et du plugin **Docker Compose** sur Ubuntu. Pour les autres distributions (Debian, Fedora, Arch…), consultez la [documentation officielle de Docker](https://docs.docker.com/engine/install/).

#### 1. Désinstaller d'éventuelles anciennes versions

```bash
sudo apt-get remove docker docker-engine docker.io containerd runc
```

#### 2. Configurer le dépôt officiel Docker

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg

sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
  sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
```

#### 3. Installer Docker Engine et le plugin Compose

```bash
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

{{< callout type="tip" title="Utiliser Docker sans sudo" >}}
Pour éviter de préfixer chaque commande par `sudo`, ajoutez votre utilisateur au groupe `docker`, puis reconnectez-vous :

```bash
sudo usermod -aG docker "$USER"
newgrp docker
```
{{< /callout >}}

### macOS 🍏

Suivez la documentation officielle pour installer **Docker Desktop for Mac** (ou une alternative légère comme **OrbStack** / **Colima**) : [docs.docker.com/desktop/install/mac-install/](https://docs.docker.com/desktop/install/mac-install/).

Docker Compose est inclus par défaut.

### Windows 🪟

Sous Windows, deux approches sont recommandées :

1. **Docker Desktop avec le backend WSL 2** (recommandé) : activez WSL 2 puis installez [Docker Desktop for Windows](https://docs.docker.com/desktop/install/windows-install/).
2. **Une machine virtuelle Ubuntu** (via VirtualBox, VMware ou Multipass) si votre poste ne supporte pas WSL 2.

## Vérifier son installation

Dans un terminal, exécutez :

```bash
docker -v
docker compose version
```

Si tout fonctionne correctement, vous obtiendrez une sortie similaire à :

```text
Docker version 27.x.x, build ...
Docker Compose version v2.x.x
```

{{< callout type="note" title="Docker Compose v1 vs v2" >}}
Dans les anciens tutoriels, la commande s'écrivait avec un tiret (`docker-compose`). Depuis Docker Compose v2, il s'agit d'un sous-module natif de Docker : `docker compose` (sans tiret).
{{< /callout >}}
