---
title: "Local Newsletter (Pattern Observer)"
subtitle: "Mise en pratique du Design Pattern Observer en PHP (Enums, readonly, interfaces, webhook HTTP)"
type: "2_exercise"
weight: 40
slides: false
toc: true
aliases:
  - /sujets/observer/
---

## 1 — Les nouvelles

Créez un enum `App\NewsType` de type `string` qui aura les 3 valeurs suivantes :

- `Politics`
- `Sports`
- `International`

Créez ensuite une classe `App\News` avec 3 propriétés publiques `readonly` :

- `title` : `string`
- `content` : `string`
- `type` : `App\NewsType`

qui seront définies au constructeur, **déclaré en privé**.

Enfin, créez 3 méthodes statiques :

```php
public static function CreateNewsAboutPolitics(string $title, string $content): self
public static function CreateNewsAboutSports(string $title, string $content): self
public static function CreateNewsAboutInternational(string $title, string $content): self
```

Créez un tableau mélangé de news comme suit :

- 3 news de politique
- 2 news de sport
- 4 news de relations internationales

```php
$news = [
    News::CreateNewsAboutPolitics("La politique locale en ébullition", "Les débats s'intensifient avant les prochaines élections."),
    News::CreateNewsAboutSports("Victoire éclatante de l'équipe locale", "Un match mémorable pour les fans de football."),
    News::CreateNewsAboutInternational("Sommet mondial sur le climat", "Des accords importants ont été signés pour l'avenir de la planète."),
    News::CreateNewsAboutPolitics("Débats parlementaires tendus", "L'opposition demande de nouvelles réformes économiques."),
    News::CreateNewsAboutSports("Nouveau record battu !", "Un athlète local a dépassé toutes les attentes."),
    News::CreateNewsAboutInternational("Crise diplomatique en cours", "Des tensions croissantes entre deux nations voisines."),
    News::CreateNewsAboutPolitics("Élections primaires approchent", "Les candidats multiplient les meetings à travers le pays."),
    News::CreateNewsAboutInternational("Traité de paix signé", "Un accord historique met fin à des décennies de conflit."),
    News::CreateNewsAboutInternational("Découverte archéologique majeure", "Un site ancien révèle des secrets insoupçonnés."),
];
```

---

## 2 — Abonnés

### 2.1 — L'interface

Créez une interface nommée `App\SubscriberInterface`. Cette interface déclarera une méthode `update` qui prendra en paramètre une `News` et ne renverra pas de valeur (`void`).

### 2.2 — L'abonné

Créez une classe `App\UserSubscriber` qui représentera l'abonné au journal. Cette classe aura un `name` publiquement déclaré et devra implémenter l'interface `SubscriberInterface`.

La méthode `update` devra afficher lors de son appel le message suivant :

```text
{{NAME}} a lu la nouvelle : {{TITLE}} - {{TYPE}}
```

Créez ensuite 3 abonnés :

- Pierre
- Florent
- Charles

---

## 3 — L'agence de presse

### 3.1 — L'interface

Créez une interface `App\NewsEmitter` qui aura 3 méthodes publiques :

- `registerSubscriber` qui prendra un `SubscriberInterface` en paramètre.
- `removeSubscriber` qui prendra également un `SubscriberInterface` en paramètre.
- `notifySubscribers` qui prendra une `News` en paramètre.

### 3.2 — L'agence

Créez une classe `App\NewsAgency` qui implémente l'interface `App\NewsEmitter`. Cette classe devra gérer un tableau d'abonnés. À l'appel de `notifySubscribers`, il faudra appeler la méthode `update` de tous les abonnés enregistrés.

---

## 4 — Scénario complet

Voici le déroulé du scénario à exécuter :

1. Créer une nouvelle `NewsAgency`.
2. Créer 3 `UserSubscriber` : Pierre, Florent et Charles.
3. Envoyer une news (aucun abonné ne la reçoit).
4. Enregistrer `Pierre` et `Florent` dans la `NewsAgency`.
5. Envoyer des news.
6. Enregistrer `Charles` dans la `NewsAgency`.
7. Envoyer des news.
8. Désenregistrer `Charles`.
9. Envoyer des news.

---

## Aller plus loin

Créez un nouveau `Subscriber` de type `WebsiteSubscriber`. Cette classe, à chaque news reçue, devra envoyer une requête HTTP **POST** vers l'extérieur (vous pouvez utiliser [webhook.site](https://webhook.site/) pour observer les requêtes reçues).

- [Protocole HTTP (MDN)](https://developer.mozilla.org/fr/docs/Web/HTTP/Guides/Overview)
- [Exemple cURL avec PHP](https://www.php.net/manual/en/curl.examples-basic.php)
