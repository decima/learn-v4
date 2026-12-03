---
title: "Activité 4 — Crontabs et fstab"
subtitle: "Automatiser des tâches périodiques et configurer les montages persistants"
type: "2_exercise"
level: 3
weight: 40
---

## Exercice 1 - Crontabs

A Partir des configurations suivantes, définir en Français a quel moment chaque programme est lancé selon les configurations suivantes :

```bash
30    23     *    *       *       script1
0     8      *    *       0       script2
30    9-17   *    *       1-5     script3
*     *      *    *       *       script4
5     20     29   2       *       script5
0     *      *    *       *       script6
0     */6    *    *       *       script7
0     10     *    *       1,3,5   script8
23    0-20/2 *    *       *       script9
10    2-10/5 1,10 1-10/2  *       script10
```

## Exercice 2 - BTC

On souhaite récupérer dans un fichier de logs le cours du bitcoin, toutes les 10 minutes

<details>
<summary>Outils nécessaires</summary>

- curl
- jq

</details>

Avant de commencer, il faut définir à quoi servent chacun des outils

- Créer un script qui va appeler l’api suivante et extraire le prix en float en euro pour 1 BTC.

```text
https://api.coindesk.com/v1/bpi/currentprice.json
```

- Définir une crontab qui va récupérer toutes les 10 minutes le prix du bitcoin, de 9h à 17h, du lundi au vendredi et l’écrire à la suite dans `/var/log/btc.log`

## Exercice 3 - fstab

Pour cet exercice, un disque a été ajouté à chacune des machines de M1 à M9. Ce disque fait 4GB.

- Créez une partition sur le disque en ligne de commande
- Formatez la au format `ext4`
- Montez le disque /mnt/myDisk
- Configurez la fstab pour que le montage soit automatique
Si tout est bien fait, vous pourrez redémarrer la machine et vérifier que tout fonctionne.

Une fois tout cela fait, assurez-vous que la machine peut être redémarrée **sans** que le disque soit attachée à celle-ci. (*il faudra demander au professeur pour cette étape*).

## Exercice 4 - NFS

Un point de montage NFS a été créé sur le serveur m10.vms.re. Votre objectif est de monter ce point de montage sur votre machine M1/M9.

- Le disque est disponible sur [m10.vms.re](http://m10.vms.re) à l’emplacement `/var/nfs/general`
- Tout a été configuré coté m10, vous n’aurez rien à faire de ce coté là.
- Montez le disque sur `/mnt/myRemoteDisk`
- Configurez la fstab pour que le montage soit automatique
Si tout est bien fait, vous pourrez redémarrer la machine et vérifier que si le serveur m10 n’est pas disponible, votre machine ne crash pas. (partie à voir avec l’enseignant)

Une fois cela fait, allez ajouter une ligne dans le fichier coucou.txt **depuis votre machine** sur /mnt/myRemoteDisk/coucou.txt

Retrouvez la règle de configuration déclarée sur m10.vms.re.

Enfin, en reprenant le disque monté en exercice 3, mettre en place un système de partage fstab avec le collègue de la machine d’avant.

**(spoilers : l’utilisateur de m1 devra permettre à m9 de se connecter)**

Faire en sorte de se connecter à la machine d’après vous.

**(spoilers 2 : l’utilisateur de m9 devra se connecter à m1)**

## Exercice 5 - Aller plus loin 🧌

- [Linux From Scratch](https://fr.linuxfromscratch.org/view/lfs-systemd-stable/)
