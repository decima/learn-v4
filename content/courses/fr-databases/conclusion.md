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
| Requiert peu de ressources pour tourner             | ✅ ✅           | ✅          | ☑️      | ❌             | ❌     |
| Propriétés imbriquées (nested)                      | ❌              | ☑️ (JSONB) | ✅ ✅    | ✅ ✅          | ❌     |

- Durant les différents TPs vous avez utilisé mon serveur dédié avec mes instances, mais existe-t-il des solutions pas
  cher/gratuites en ligne ?

---

| Solution | Offre gratuite | Limitations en gratuit | Prix d'entrée |
|---|---|---|---|
| [Neon](https://neon.tech/) / [Supabase](https://supabase.com/) (PostgreSQL) | Oui | 500 Mo stockage, mise en veille auto | ~19-25 $/mois |
| [MongoDB Atlas](https://www.mongodb.com/atlas/database) | Oui | 512 Mo (cluster partagé M0) | ~9 $/mois (Flex) |
| [Neo4j AuraDB](https://neo4j.com/pricing/) | Oui | 200k nœuds, 400k relations | ~65 $/mois |
| [Upstash](https://upstash.com/) / [Redis Cloud](https://redis.io/pricing/) | Oui | 30 Mo RAM (Redis Cloud) ou 500k cmds/mois (Upstash) | ~5-7 $/mois |
| [Elastic Cloud](https://www.elastic.co/cloud/) | Trial 14j | Pas de free tier permanent (préférer Docker en dev) | ~95 $/mois 😱 |

Et sinon...

---

La solution alternative consiste à installer Docker sur un serveur VPS et à faire tourner dessus les différentes bases :

| Provider     | Prix mini | Specs             |
|--------------|-----------|-------------------|
| OVH          | 7€        | 2Go RAM, 40Go SSD |
| Scaleway     | 8€        | 2Go RAM, 20Go     |
| DigitalOcean | 12$       | 2Go RAM, 50Go SSD |

[Comparatif d'hébergeurs VPS (`henri.run/r/tTL`)](https://henri.run/r/tTL)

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
