---
title: "TP 2 — Hackerman"
subtitle: "Challenge ludique en ligne de commande Linux : scripts, permissions, comptage et réseau"
type: "2_exercise"
level: 2
weight: 2
---

{{< callout type="note" title="Objectif du TP" >}}
Manipuler les commandes essentielles du système GNU/Linux au travers d'un exercice ludique type *Capture The Flag* (CTF).

**Travail attendu** : enrichissez votre glossaire personnel (au format Markdown) avec toutes les commandes Linux rencontrées.
{{< /callout >}}

## Mise en place

Importez la machine virtuelle fournie pour le TP (fichier `.ova` dans VirtualBox) ou connectez-vous à l'environnement dédié.

## Mission : Hackerman

{{< callout type="important" title="Votre objectif" >}}
Récupérer les **5 clés** permettant de reconstituer le mot de passe d'accès au challenge.
{{< /callout >}}

Un compte administrateur (*sudoer*) dédié au scénario est présent sur la machine virtuelle de TP (`hackerman`, mot de passe communiqué en séance). Les 5 scripts de vérification (`KEY_1` à `KEY_5`) ont été déposés dans un dossier de votre *home directory*.

## Clé 1 : Retrouver et exécuter les scripts

{{< callout type="tip" title="Commandes utiles" >}}
`ls`, `cd`, `man`
{{< /callout >}}

1. Rendez-vous dans votre *home directory* (`~`) et listez son contenu (y compris les fichiers cachés !).
2. Pour exécuter un programme local nommé `test`, la syntaxe est :

```bash
./test
./test ARGUMENT1 ARGUMENT2 ...
```

3. Exécutez `KEY_1` pour obtenir le premier fragment.

## Clé 2 : Créer une arborescence et écrire des fichiers

{{< callout type="tip" title="Commandes utiles" >}}
`mkdir`, `nano`, `echo`, redirection `>`, `sudo`, `man`
{{< /callout >}}

Pour la seconde clé, créez un dossier `/security` à la racine du système, contenant deux fichiers nommés `1` et `2` ayant respectivement pour contenu exact :

- fichier `1` : `1110 1011` *(soit `EB` en hexadécimal)*
- fichier `2` : `0011 1001` *(soit `39` en hexadécimal)*

Une fois les fichiers créés, lancez le script `KEY_2`.

## Clé 3 : Effacer ses traces et compter

{{< callout type="tip" title="Commandes utiles" >}}
`rm`, `ls`, `cd`, `wc`, `man`
{{< /callout >}}

{{< callout type="warning" title="Alerte !" >}}
Vous avez été repéré ! Supprimez immédiatement le dossier `/security` créé précédemment.
{{< /callout >}}

Un fichier suspect nommé `scp-871.md` se trouve dans `/etc`. Trouvez le **nombre de caractères** contenus dans ce fichier et passez ce nombre en argument au script `KEY_3` pour déverrouiller la troisième clé.

## Clé 4 : Réseau et permissions d'exécution

{{< callout type="tip" title="Commandes utiles" >}}
`ping`, `dig` / `host`, `chmod`, `ls -l`, `man`
{{< /callout >}}

1. Trouvez l'adresse IP correspondant au nom de domaine `security.fr` (et vérifiez si la machine répond).
2. Le script `KEY_4` a perdu ses droits d'exécution : utilisez `chmod` pour le rendre de nouveau **exécutable**.
3. Passez l'adresse IP trouvée en argument de `KEY_4`.

## Clé 5 : Requêter une URL avec `curl`

{{< callout type="tip" title="Commandes utiles" >}}
`apt`, `curl`, `man`
{{< /callout >}}

Une URL secrète renvoie le message suivant lorsqu'on tente d'y accéder depuis un navigateur classique :

```text
You're not CURL.
```

{{< callout type="tip" title="Question" >}}
Qu'est-ce que `curl` et comment le serveur peut-il savoir quel client effectue la requête HTTP (en-tête `User-Agent`) ?
{{< /callout >}}

Installez `curl` si nécessaire, interrogez l'URL du challenge en ligne de commande pour récupérer l'argument attendu, puis passez-le à `KEY_5`.

## Conclusion

Assemblez les 5 fragments récupérés dans l'ordre pour valider votre mission !
