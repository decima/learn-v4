---
title: "Annotations et Attributs"
subtitle: "Comprendre les annotations et attributs en PHP et leur utilisation dans Symfony."
type: "1_course"
level: 6
weight: 6
slides: true
hideTitle: true
hideCoverOnCourse: true
cover: "images/cover-5.png"
toc: true
---

# **Annotations**

> En programmation, une annotation est un élément permettant d'ajouter des méta-données à un code source.
>
>
> En PHP, les annotations sont sur les classes, les méthodes, et les attributs
>

{{< callout type="note" >}}
⚠️ Know the difference ⚠️
{{< /callout >}}

```php
/*
* Je suis un commentaire
* @Test
*/
private $property;
```

```php
/**
* Je suis une annotation
* @Test
*/
private $property;
```

---

En PHP, les annotations **ne sont pas supportées** par défaut dans le langage, on utilise en général une bibliothèque prévue pour cela.

Une annotation commence par un @ suivi du nom d'une classe. Si la classe est dans un namespace, il faut mettre un use classique dans la classe ou utiliser le chemin de déclaration complet.

Exemple :

```php
use Doctrine\ORM\Mapping as ORM;

/**
 * @Doctrine\ORM\Mapping\Entity()
 * @ORM\Table(name="mytable")
 */
class MyEntity { }
```

{{< callout type="warning" >}}
**Obsolescence des annotations Doctrine :** Les annotations PHPDoc (`@ORM\...`, `@Route(...)`) ont été **supprimées dans Symfony 7 et Doctrine ORM 3**. Elles sont présentées ici pour vous permettre de comprendre du code existant (*legacy*), mais dans tous vos projets modernes, utilisez exclusivement les **Attributs PHP 8** (`#[ORM\Entity]`, `#[Route(...)]`).
{{< /callout >}}

---

Une annotation peut être posée sur une **classe**, une **méthode** ou une **propriété** d’un objet

```php
/**
*
* Annotation sans argument :
* @Foo()  
*
* Annotation avec son argument principal :
*
* @Bar("arg1")
*
* Annotation avec une suite d'arguments : 
*
* @Person(name="henri", age=31, hair=null)
*/
class MaClass{
...
```

---

# À quoi ça sert ?

- les routes dans Symfony sont déclarées en attributs (anciennement annotations)
- les validateurs de formulaire
- la déclaration des entités Doctrine

---

# ⚡ PHP 8 ⚡

PHP 8 intègre nativement le système d'annotations via des **attributs**.

C'est le même concept :

```php
class PostsController
{
    /**
     * @Route("/api/posts/{id}", methods={"GET"})
     */
    public function get($id) { /* ... */ }
}
```

```php

class PostsController
{
    #[Route("/api/posts/{id}", methods: ["GET"])]
    public function get($id) { /* ... */ }
}
```

---

## Comment les utiliser ?

Pour les annotations, il faut utiliser une bibliothèque tierce comme **Doctrine Annotations**.
Pour les attributs, ils sont natifs dans PHP 8, il suffit de les définir et de les lire via la réflexion.
Voici un exemple d'attribut personnalisé :

```php
#[Attribute(Attribute::TARGET_CLASS | Attribute::TARGET_METHOD)]
class MyCustomAttribute
{
    public function __construct(public string $name, public int $value) {}
}
```
 

On peut ensuite l'utiliser comme ceci :

```php
#[MyCustomAttribute(name: "example", value: 42)]
class MyClass
{
    #[MyCustomAttribute(name: "methodExample", value: 7)]
    public function myMethod() {}
}

```

Pour lire les attributs, on utilise la réflexivité :

```php
$reflectionClass = new ReflectionClass(MyClass::class);
$attributes = $reflectionClass->getAttributes(MyCustomAttribute::class);
foreach ($attributes as $attribute) {
    $instance = $attribute->newInstance();
    echo $instance->name; // affiche "example"
}
```
