---
title: "Conclusion"
subtitle: "Comparatif des SGBD étudiés, hébergement et ouverture vers d'autres familles de bases de données."
type: "1_course"
level: 6
weight: 6
slides: true
cover: "images/conclusion_cover.jpg"
---

## Un petit point sur les solutions vues en cours

|                                                     | Redis / Valkey | PostgreSQL | MongoDB | Elasticsearch | Neo4j |
|-----------------------------------------------------|----------------|------------|---------|---------------|-------|
| Gestion de caches                                   | ✅ ✅           | ❌          | ❌       | ❌             | ❌     |
| Gérer des relations complexes                       | ❌              | ✅          | ☑️      | ❌             | ✅ ✅   |
| Autoriser des structures hétérogènes entre entrées  | ✅              | ☑️ (JSONB) | ✅ ✅    | ☑️            | ☑️    |
| 100% Open-Source permissif (OSI)                    | ☑️ (Valkey ✅)  | ✅ ✅       | ❌ (SSPL)| ☑️ (AGPLv3 / OpenSearch ✅)| ☑️ (GPLv3 Community) |
| Recherche Fulltext                                  | ❌              | ✅          | ☑️      | ✅ ✅          | ❌     |
| Recherche Vectorielle (IA / sémantique)             | ☑️ (RediSearch) | ☑️ (pgvector)| ☑️ (Atlas)| ✅ ✅        | ✅     |
| Requiert peu de ressources pour tourner             | ✅ ✅           | ✅          | ☑️      | ❌             | ❌     |
| Propriétés imbriquées (nested)                      | ❌              | ☑️ (JSONB) | ✅ ✅    | ✅ ✅          | ❌     |

---

## Comment choisir sa base de données ?

| Besoin principal | SGBD adapté |
|---|---|
| Intégrité stricte, transactions **ACID**, relations structurées, bilans SQL | **PostgreSQL** |
| Cache ultra-rapide (TTL), sessions, compteurs temps réel, leaderboards, files | **Redis / Valkey** |
| Données polymorphes / schémas évolutifs, documents JSON imbriqués | **MongoDB** |
| Recherche full-text tolérante aux fautes, facettes, logs, recherche vectorielle | **Elasticsearch** |
| Relations à profondeur variable, recommandations, plus court chemin, graphes sociaux | **Neo4j** |

---

## *Polyglot Persistence* : combiner plusieurs BDD en prod

En production, on ne choisit presque jamais **une seule** base pour tout faire : on associe chaque SGBD à son point fort.

```mermaid
flowchart LR
    Client["Client Web / Mobile"] --> API["API Backend"]
    API -->|"Source de vérité (ACID)"| PG[("PostgreSQL")]
    API -->|"Recherche full-text & facettes"| ES[("Elasticsearch")]
    API -->|"Cache TTL & classements"| RD[("Redis")]
    PG -.->|"Synchronisation / Indexation"| ES
```

**Deux patterns essentiels à retenir :**
- **Cache-Aside (Redis)** : l'API vérifie Redis → `MISS` → requête PostgreSQL → écriture en cache avec **TTL** → prochain appel en `HIT`.
- **Synchronisation vers l'index (Elasticsearch)** : toute création/modification dans la source de vérité doit mettre à jour l'index de recherche (et invalider le cache concerné).

---

## ACID vs Cohérence éventuelle (aperçu CAP)

- **ACID (PostgreSQL)** : garantit qu'une transaction est **Atomique, Cohérente, Isolée et Durable** (indispensable pour un paiement, une réservation ou un stock).
- **Cohérence éventuelle (*BASE* / systèmes distribués)** : dans un cache (**Redis**) ou un moteur d'indexation (**Elasticsearch**), la donnée peut avoir quelques millisecondes ou secondes de décalage — c'est le prix de la vitesse et de la scalabilité.
- **Théorème CAP** *(en distribué)* : en cas de coupure réseau (**P**artition), un système doit choisir entre **C**ohérence stricte (refuser d'écrire plutôt que servir une vieille donnée) ou **A**vailability / Disponibilité (répondre quand même avec un risque de décalage).

---

## Hébergement : offres managées (tarifs indicatifs 2026)

Durant les TPs vous avez utilisé mon serveur dédié, mais il existe des offres cloud managées (souvent avec un *free tier* pour prototyper) :

| Solution | Offre gratuite | Limitations en gratuit | Prix d'entrée payant |
|---|---|---|---|
| [Neon](https://neon.tech/) (PostgreSQL) | Oui | 1 Go / projet, scale-to-zero auto (5 min) | Pay-as-you-go (0 \$ de base) |
| [Supabase](https://supabase.com/) (PostgreSQL) | Oui | 500 Mo, pause après 7 jours d'inactivité | 25 \$/mois (Pro) |
| [MongoDB Atlas](https://www.mongodb.com/atlas/database) | Oui | 512 Mo (cluster partagé M0, pause 30j) | ~8 \$/mois (Flex) |
| [Neo4j AuraDB](https://neo4j.com/pricing/) | Oui | 200k nœuds, 400k relations (pause 72h) | ~65 \$/mois (Pro) |
| [Upstash](https://upstash.com/) / [Redis Cloud](https://redis.io/pricing/) | Oui | 250 Mo & 500k cmds/mois (Upstash) · 30 Mo RAM (Redis Cloud) | ~5 \$/mois (Redis) · PAYG (Upstash) |
| [Elastic Cloud](https://www.elastic.co/cloud/) | Trial 14j | Pas de free tier permanent (préférer Docker en dev) | ~25 \$/mois (Serverless) · ~99 \$/mois (Hosted) 😱 |

---

## Alternative : VPS + Docker & Crédits étudiants

On peut aussi louer un **VPS** et y déployer ses bases avec **Docker Compose** :

| Provider | Prix mini (2026) | Specs d'entrée |
|---|---|---|
| **OVHcloud** | ~5 €/mois (VPS-1) | 2 vCPU, **4 Go RAM**, 40 Go NVMe |
| **Scaleway** | ~6,55 €/mois (`DEV1-S`) *(micro `STARDUST` ~1 €)* | 2 vCPU, **2 Go RAM**, 20 Go NVMe |
| **DigitalOcean** | 12 \$/mois *(dès 4 \$ en 512 Mo / 6 \$ en 1 Go)* | 1 vCPU, **2 Go RAM**, 50 Go SSD |

[Comparatif d'hébergeurs VPS (`henri.run/r/tTL`)](https://henri.run/r/tTL)

{{< callout type="tip" title="Crédits Cloud gratuits & offres étudiants" >}}
- **Azure for Students** : **100 \$ de crédits** (12 mois, **sans carte bancaire** avec votre email étudiant).
- **Google Cloud (GCP)** : **300 \$ de crédits** offerts sur 90 jours (+ free tier permanent sur certains services).
- **AWS Free Tier** : 12 mois gratuits sur les petites instances (EC2, RDS) + crédits via **AWS Educate**.
- **GitHub Student Developer Pack** : crédits DigitalOcean, MongoDB Atlas, domaines et outils pro gratuits avec votre statut étudiant.
{{< /callout >}}

---

**Et les autres ?**

Le module n’est pas assez long donc il a fallu faire des choix. Les laissés-pour-compte qu’on n’a pas abordés, et qui
seront étudiés très rapidement ici :

- XML 🤔
- InfluxDB

---

## XML

XML n’est pas une base de données à proprement parler mais un format vu *lors du cours de Structures de données.*

```xml
<?xml version="1.0" encoding="ISO-8859-1"?>
<catalog>
    <cd>
        <title lang="FR">Empire Burlesque</title>
        <artist>Bob Dylan</artist>
        <country>USA</country>
        <company>Columbia</company>
        <price>10.90</price>
        <year>1985</year>
    </cd>
    <cd>
        <title lang="EN">Hide your heart</title>
        <artist>Bonnie Tyler</artist>
        <country>UK</country>
        <company>CBS Records</company>
        <price>9.90</price>
        <year>1988</year>
    </cd>
    <cd>
        <title lang="EN">Greatest Hits</title>
        <artist>Dolly Parton</artist>
        <country>USA</country>
        <company>RCA</company>
        <price>9.90</price>
        <year>1982</year>
    </cd>
</catalog>
```

Mais par certains côtés, XML offre :

---

Une structure de données via le format XSD (XML Schema Definition)

```xml
<?xml version="1.0" encoding="utf-8"?>
<!-- Created with Liquid Technologies Online Tools 1.0 (https://www.liquid-technologies.com) -->
<xs:schema attributeFormDefault="unqualified" elementFormDefault="qualified"
           xmlns:xs="http://www.w3.org/2001/XMLSchema">
    <xs:element name="catalog">
        <xs:complexType>
            <xs:sequence>
                <xs:element maxOccurs="unbounded" name="cd">
                    <xs:complexType>
                        <xs:sequence>
                            <xs:element name="title">
                                <xs:complexType>
                                    <xs:simpleContent>
                                        <xs:extension base="xs:string">
                                            <xs:attribute name="lang" type="xs:string" use="required"/>
                                        </xs:extension>
                                    </xs:simpleContent>
                                </xs:complexType>
                            </xs:element>
                            <xs:element name="artist" type="xs:string"/>
                            <xs:element name="country" type="xs:string"/>
                            <xs:element name="company" type="xs:string"/>
                            <xs:element name="price" type="xs:decimal"/>
                            <xs:element name="year" type="xs:unsignedShort"/>
                        </xs:sequence>
                    </xs:complexType>
                </xs:element>
            </xs:sequence>
        </xs:complexType>
    </xs:element>
</xs:schema>
```

---

Un langage de mise en forme et de transformation **XSLT** (*eXtensible Stylesheet Language Transformations*)

```xml
<?xml version="1.0" encoding="ISO-8859-1"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
    <xsl:template match="/">
        <html>
            <body>
                <h2>My CD Collection</h2>
                <table border="1">
                    <tr bgcolor="#9acd32">
                        <th>Title</th>
                        <th>Artist</th>
                        <th>Country</th>
                        <th>Company</th>
                        <th>Price</th>
                        <th>Year</th>
                    </tr>
                    <xsl:for-each select="catalog/cd">
                        <tr>
                            <td>
                                <xsl:value-of select="title"/>
                            </td>
                            <td>
                                <xsl:value-of select="artist"/>
                            </td>
                            <td>
                                <xsl:value-of select="country"/>
                            </td>
                            <td>
                                <xsl:value-of select="company"/>
                            </td>
                            <td>
                                <xsl:value-of select="price"/>
                            </td>
                            <td>
                                <xsl:value-of select="year"/>
                            </td>
                        </tr>
                    </xsl:for-each>
                </table>
            </body>
        </html>
    </xsl:template>
</xsl:stylesheet>
```

---

Un langage de requêtes avec XPath

- Tous les éléments enfant de catalogue :  `/catalog/*`
- 2ème “cd” de catalog : `/catalog/cd[2]`
- Tous les éléments title : `/catalog/cd/title`
- Tous les éléments title où qu’ils soient : `//title`
- Tous les contenus de title où qu’ils soient, en filtrant pour l’attribut lang = “FR” `//title[@lang='FR']/text()`
- La somme de tous les éléments price où qu’ils soient dans catalog `sum(/catalog//price)`

---

## InfluxDB (Time-series Database - TSDB)

Une Time-series Database est une base de données temporelle.

InfluxDB (2013) est une base de données de séries temporelles (TSDB).

Une TSDB est une base qui permet d'enregistrer ou récupérer des données associées à un **`timestamp`**.

Très souvent ces bases de données sont utilisées dans la surveillance de valeurs comme la météo, le cours d'une devise,
ou encore l'usage de ressources sur un serveur.

### Qui l'utilise ?

Trivago, Indeed, Adobe, Axa, Cisco, Ebay, Oracle, PayPal

---

### Termes

- **Bucket**

  Un Bucket est l'équivalent d'une base de données, c'est un ensemble de mesures.

> Dans le cadre de surveillance d'un ordinateur on pourrait l'appeler **Monitoring**

- **Measurement**

  Une mesure (*measurement*) est un ensemble de points qui se rapportent à une même donnée.

> Pour du **monitoring**, on peut prendre comme exemple l'usage de la mémoire **memory**.

- **Point**

  Un point représente un ensemble de champs et de tags à un instant donné.

> Pour notre mesure **memory**, on parlera du point du **24 octobre 2026 à 08:47:21.322**

---

- **Field**

  Un champ est une clé/valeur pour un point et une mesure donnée.

> Notre point **memory** du **24 octobre 2026 à 08:47:21.322** contient les champs `memory_free: 4Go`,
> `memory_allocated: 3Go`, `memory_used: 27Go`.

- **Tag**

  Un tag représente une valeur textuelle indexée associée à un point pour permettre de filtrer certaines valeurs.

> Notre point **memory** du **24 octobre 2026 à 08:47:21.322** fait partie du serveur **SERVER_A** : on ajoute donc un
> tag `hostname: SERVER_A`.

---

### Cas d’usage

- Pourquoi utiliser une TSDB
    - Lorsque le temps a une réelle importance
    - Lorsqu'on a besoin de stocker rapidement une donnée temporalisée.
    - Pour mesurer une évolution

---

## …et les incontournables aujourd'hui

{{< columns >}}
{{< column width="50%" >}}
### Bases vectorielles (IA / RAG)
Stockent des *embeddings* (vecteurs numériques) pour effectuer des recherches par **similarité sémantique** (et non par mot-clé exact).
- **pgvector** (extension PostgreSQL)
- **Qdrant**, **Milvus**, **Weaviate**

### Bases embarquées & Analytique (OLAP)
- **SQLite** : la base la plus déployée au monde (mobile, desktop, edge, zéro serveur).
- **DuckDB** : le « SQLite de l'analytique » (requête directement des fichiers Parquet/CSV/JSON massifs en colonnes).

### Autres NoSQL / Colonnes
- **Apache Cassandra** (colonnes distribuées, haute écriture)
- **Google BigQuery / ClickHouse** (analytique colonne)
- **CouchDB**, **ArangoDB**
{{< /column >}}

{{< column width="50%" >}}
![https://db-engines.com/en/ranking](images/rankings.png)
https://db-engines.com/en/ranking
{{< /column >}}
{{< /columns >}}

---

{{< centered >}}
# henri.run/r/OTc
{{< figure src="/assets/qr/qr_def47ccd3241d1b6.png" alt="QR Code questionnaire de sortie" width="220px" align="center" >}}
{{< /centered >}}
