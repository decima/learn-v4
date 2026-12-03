---
title: "Activité 1 — Mise en place de la stack Grafana"
subtitle: "Déployer et configurer une stack de monitoring complète"
type: "2_exercise"
level: 2
weight: 10
---

Pour ces activités, on va prendre les les informations d'accès aux serveurs de TP.

## Partie 1 - **Prometheus**

{{< callout type="note" title="Note" >}}
Qu’est ce que **Prometheus** ?
{{< /callout >}}

En utilisant ce que vous avez vus dans le cours de , créer une configuration docker-compose pour lancer Prometheus.

Cette instance de Prometheus devra tourner sur le **port 9090** (ou sur traefik si vous avez déjà fini le projet du cours de ).

<details>
<summary>Si tout se passe bien, vous devriez pouvoir accéder à Prometheus depuis le port 9090.</summary>

{{< figure src="../images/04_activite1_grafana_07.png" width="80%" align="center" >}}

</details>

## Partie 2 - Exporters

{{< callout type="note" title="Note" >}}
Dans Prometheus, qu’est-qu’un Exporter ? 
Quels exporters sont les plus connus ? 
Comment interagit Prometheus avec les exporters ?
{{< /callout >}}

Trouvez les exporters pour récupérer les metrics :

  - de Docker
  - du serveur
Toujours en utilisant le docker-compose.yml, ajoutez les exporters trouvés précédemment. 
N’exposez pas les ports.

{{< callout type="note" title="Note" >}}
Quelle configuration devez-vous mettre en place côté Prometheus pour permettre aux exporters d’être récupérés par Prometheus ?
{{< /callout >}}

### Requêtes

- En utilisant l’interface de Prometheus, trouvez la requête qui vous permet de voir l’usage processeur.
- Comment connaître la moyenne sur 5 minutes de l’usage CPU.

### Nginx

Créez un réseau `metrics` sur lequel ajouter Prometheus et créez également un dossier `nginx`.

<details>
<summary>Créez un sous-dossier `website` dans le dossier `nginx`</summary>

On va créer les 3 pages suivantes :

#### website/index.html

```html
<h1>Hello website</h1>
<a href="/page1.html">Page 1</a><br/>
<a href="/page2.html">Page 2</a> 
```

#### website/page1.html

```html
<h1>About this page</h1>
This is a page one.
```

#### website/page2.html

```html
<h1>About this second page</h1>
And this is a page too.
```

</details>

<details>
<summary>Créez une configuration docker-compose :</summary>

- Créez une configuration qui permet de lancer un `nginx:1.23` qui servira le dossier `website` sur `/usr/share/nginx/html` au port **8150:80**
- Créez un réseau interne au docker-compose nommé `internal-website` et ajouter également le réseau `metrics`
- Créez un fichier `stub.conf` avec le contenu suivant :

```text
server {
    listen 0.0.0.0:8080;
    server_name 127.0.0.1 localhost website;
    location /nginx_status {
        stub_status on;
        allow all;
    }
}
```

  Ce fichier devra être partagé dans le conteneur nginx. Il va permettre d’exposer sur le port 8080 du conteneur la page /nginx_status.

  Le fichier devra être partagé dans le conteneur sur le fichier `/etc/nginx/conf.d/stub.conf`

<details>
<summary>Solution si besoin 🙂</summary>

```yaml
version: "3.7"
networks:
  internal-website: ~
  metrics:
    external: true
services:
  website:
    image: nginx:1.23
		networks: 
			- internal-website
    ports:
      - 8150:80
    volumes:
      - ./website:/usr/share/nginx/html
      - ./stub.conf:/etc/nginx/conf.d/stub.conf
```

</details>

- Rajoutez la configuration de l’exporteur pour qu’il ait accès à nginx via l’adresse website:8080, et à prometheus.
- Nommez l’exporteur : nginx-exporter.
- Connectez enfin l’nginx exporter vers prometheus via le réseau `metrics`

</details>

## Partie 3 - Grafana

{{< callout type="note" title="Note" >}}
Qu’est-ce que Grafana ?
{{< /callout >}}

Rajoutez dans le docker-compose de **prometheus** une configuration pour lancer Grafana.

L’objectif de cette partie est la découverte de Grafana, comment il peut être utilisé.

Trouvez comment :

- Récupérez l’usage du CPU
- Récupérez l’usage du CPU par conteneur
- Récupérez les statistiques d’usages et l’état sur service `website`
- Enfin, si le CPU dépasse 95% ajouter une alerte.

## Partie 4 - Custom exporters

Votre entreprise a développé une super application de Todo-list en Go.

Vous souhaitez surveiller :

- Le nombre de tâches
- Le nombre de tâches supprimées
- Le nombre de tâches marquées comme traitées
- Déclencher une alerte si l’usager du service procrastine.
Pour ça, on va utiliser ce projet

Une première mesure a été mise en place dans le code, à vous d’ajouter les mesures qui vous semblent importantes et les remonter dans grafana.

Enfin, faire un dashboard des données et mettre en place de l’alerting.
