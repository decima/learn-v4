---
title: "TP 2 — Hackerman"
subtitle: "Mission en ligne de commande : retrouver 5 clés sur une machine Linux"
type: "2_exercise"
level: 2
weight: 2
---

{{< callout type="note" title="Objectif du TP" >}}
Mettre en pratique l'ensemble des commandes système vues en cours au travers d'une mission ludique en 5 étapes, et compléter votre glossaire personnel des commandes Linux.
{{< /callout >}}

## Mise en place

Importez la VM fournie (`tp2.ova` dans VirtualBox) ou connectez-vous en SSH à votre machine de TP avec le compte `hackerman` (membre des *sudoers*, mot de passe communiqué en séance).

Les 5 scripts (`KEY_1` à `KEY_5`) ont été cachés dans un dossier caché de votre *home directory* (`~`).

## Les 5 clés à déverrouiller

1. **Clé 1 — Fichiers cachés & exécution** : retrouvez le dossier caché dans `~` (`ls -la`) et exécutez `./KEY_1`.
2. **Clé 2 — Création de fichiers avec privilèges** : créez `/security` et deux fichiers `1` (contenant `1110 1011`) et `2` (contenant `0011 1001`), puis exécutez `./KEY_2`.
3. **Clé 3 — Nettoyage & comptage** : supprimez immédiatement `/security` (`sudo rm -rf /security`), comptez le nombre de caractères du fichier `/etc/scp-871.md` avec `wc`, et passez ce nombre en argument de `./KEY_3`.
4. **Clé 4 — Réseau & permissions** : trouvez l'adresse IP de `security.fr` (`ping` / `dig`), rendez `KEY_4` exécutable (`chmod +x KEY_4`), puis lancez `./KEY_4 <IP>`.
5. **Clé 5 — Client HTTP `curl`** : interrogez l'URL du challenge avec `curl` (qui vérifie le `User-Agent`), récupérez l'argument retourné et passez-le à `./KEY_5`.

Assemblez les 5 fragments obtenus pour valider votre mission !
