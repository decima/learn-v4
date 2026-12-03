---
title: "Redis"
subtitle: "Une base de données en mémoire clé-valeur."
type: "1_course"
level: 2
weight: 2
slides: true
cover: "images/redis_cover.jpg"
---

{{< columns >}}
{{< column width="25%" >}}
{{< figure src="images/inline_redis_1.svg" alt="Logo Redis" width="180px" align="center" >}}
{{< /column >}}

{{< column width="75%" >}}
Redis (2009) est une base de données **in-memory** orientée **clé-valeur** (KV-store) et structures de données.
À chaque clé on peut associer une durée de vie (*Time To Live* — **TTL**).

{{< callout type="note" >}}
**Évolution des licences** : en mars 2024, Redis a quitté la licence BSD pour des licences source-available (RSALv2/SSPLv1), déclenchant le fork communautaire **Valkey** (Linux Foundation, 100% compatible Redis). Redis 8 a depuis réintroduit une option AGPLv3.
{{< /callout >}}

# Qui utilise Redis ?

- X (Twitter)
- GitHub
- Pinterest
- Snapchat
- StackOverflow
- Uber
- Airbnb...
{{< /column >}}
{{< /columns >}}

---

# Différentes structures de stockage

## KV-Store & Listes

{{< columns >}}
{{< column width="50%" >}}
### KV-Store

Pour une clé, on stocke une valeur simple.

```
GET  SET
```
{{< /column >}}

{{< column width="50%" >}}
### Listes (LIST)

Les listes sont ordonnées et sont performantes (`O(1)`) pour être lues ou modifiées à partir du début ou de la fin.

> 🤔 Une histoire de file d'attente et de pile…

```text
LPUSH   RPUSH   LPOP   RPOP
LRANGE  LLEN    LTRIM
```

{{< small-text >}}
Note : `LSET` et `LINSERT` existent bien pour modifier/insérer au milieu d'une liste, mais en complexité `O(n)` (parcours linéaire).
{{< /small-text >}}
{{< /column >}}
{{< /columns >}}

---

## Sets & Sets Ordonnés

{{< columns >}}
{{< column width="50%" >}}
### Sets (SET)

Les sets sont des boîtes de valeurs uniques. On peut déposer une valeur, vérifier si une valeur est dans le SET, et en
prendre une au hasard (`SRANDMEMBER` sans la retirer, `SPOP` en la retirant).

```text
SADD    SREM    SISMEMBER
SMEMBERS  SPOP  SRANDMEMBER
```
{{< /column >}}

{{< column width="50%" >}}
### Sets Ordonnés (ZSET)

Comme les sets, les Sets Ordonnés ne peuvent contenir que des valeurs uniques. La différence est que chaque valeur possède un score qui donne l'ordre de la liste (deux valeurs peuvent avoir le même score).

```text
ZADD   ZINCRBY   ZPOPMIN   ZPOPMAX
ZRANGE key 0 -1 REV WITHSCORES
```
{{< /column >}}
{{< /columns >}}

## Hashes (HASH) & Commandes transverses

{{< columns >}}
{{< column width="55%" >}}
Les Hashes sont des dictionnaires de champs/valeurs, parfaits pour représenter un objet complexe.

```text
HSET HGET HGETALL HDEL
```

{{< small-text >}}
(Note : `HMSET` est déprécié depuis Redis 4.0, `HSET` accepte directement plusieurs couples champ/valeur.)
{{< /small-text >}}
{{< /column >}}

{{< column width="45%" >}}
### Commandes clés & bases

- `SELECT <n>` : changer de base logique (0 à 15/31).
- `EXPIRE <clé> <sec>` : définir une expiration.
- `TTL <clé>` : consulter le temps de vie restant.
- `DEL <clé>` / `KEYS <motif>` : supprimer ou lister (dev uniquement).
{{< /column >}}
{{< /columns >}}

---

# Cas d'usage

- Dans quels cas peut-on utiliser Redis ?
    - Mise en cache (durée de vie)
    - Sessions (durée de vie)
    - Leaderboard (ZSET)
    - Files d'attente
    - Géolocalisation
    - ...

  Tout ce qui demande de la **vitesse** 🏃‍♀️

---

{{< callout type="important" >}}
**Redis n'est pas strictement ACID par défaut.**
{{< /callout >}}

- **In-Memory avant tout** : pour privilégier la latence (< 1 ms), les écritures ne sont pas synchronisées sur disque à chaque commande par défaut.
- **Persistance configurable** : Redis propose deux mécanismes complémentaires : **RDB** (snapshots périodiques) et **AOF** (*Append Only File*, journal des commandes).
- **Transactions** : `MULTI` / `EXEC` exécute un lot de commandes de façon atomique (serveur mono-thread), mais **sans `ROLLBACK`** automatique en cas d'erreur d'exécution.
