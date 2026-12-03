---
title: "Installer Node.js"
weight: 3
---
Pour travailler sereinement avec **Node.js** et pouvoir changer facilement de version d'un projet à l'autre, la méthode recommandée est d'utiliser un gestionnaire de versions comme **NVM** (*Node Version Manager*).

## macOS & Linux 🐧🍏

1. **Installer NVM** en suivant la [documentation officielle de nvm-sh](https://github.com/nvm-sh/nvm#installing-and-updating) :

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
```

2. **Relancer le terminal** afin que la commande `nvm` soit chargée dans votre shell (`~/.zshrc` ou `~/.bashrc`).

3. **Installer la dernière version LTS de Node.js** :

```bash
nvm install --lts
nvm use --lts
```

4. **Vérifier l'installation** :

```bash
node -v
npm -v
```

## Windows 🪟

Sous Windows, deux options simples existent :

- **Via `nvm-windows`** : téléchargez l'installeur depuis [github.com/coreybutler/nvm-windows/releases](https://github.com/coreybutler/nvm-windows/releases), puis dans un terminal :

```powershell
nvm install lts
nvm use lts
```

- **Via WSL 2 (recommandé pour le développement)** : installez Ubuntu sur WSL 2 et suivez simplement la procédure **Linux** ci-dessus.
