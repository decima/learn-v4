---
title: "Symfony — Container, Services et Compiler"
subtitle: "Injection de dépendances, Service Container, autowiring, tags et CompilerPass"
type: "1_course"
weight: 20
slides: false
toc: true
---

## Introduction

Votre application contient un tas d’objets utiles : un **Mailer**, un **Logger**, ou d’autres objets qui peuvent être utilisés pour sauvegarder des données en base de données. Presque tout ce que votre application utilise un de ces objets.

Dans Symfony, on appelle ces objets **Services **et chaque services vit dans un objet special qui est le **Service Container**. Ce **Service Container** centralise la manière dont les objets sont construits, et simplifie la vie, en proposant une architecture stable et rapide.

{{< figure src="/formations/entreprise/images/symfony_di_01.png" width="80%" align="center" >}}

---

## Le Container

Le container Symfony est une énorme **boite à services**. Cet objet a pour mission de :

- **Centraliser** les services au même endroit
- Définir des **règles d’instanciation** des services
- **Simplifier** l’usage du container.

---

## Services

Un service est une classe qui, lorsqu'elle est utilisée à travers le container, est un

<details>
<summary><strong>singleton</strong></summary>

Pour éviter de surcharger la mémoire quand ce n'est pas nécessaire.

</details>

<details>
<summary><strong>stateless</strong></summary>

{{< callout type="note" title="Note" >}} **Don't**

```php
class Mailer {
  private $destination;

  public function setDestination($destination){
    $this->destination = $destination;
  }

  public function sendWelcome(){
    ...
    mail($this->destination, "welcome");
  }
...
}
```
{{< /callout >}}

{{< callout type="note" title="Note" >}} **Do**

```php
class Mailer {
  public function sendWelcome($destination){
    ...
    mail($destination, "welcome");
  }
...}
```
{{< /callout >}}

</details>

Un service dans symfony peut être déclaré de plusieurs manières, dans le fichier services.yaml :

<details>
<summary><strong>Automatiquement</strong></summary>

```yaml
services:
    # makes classes in src/ available to be used as services
    # this creates a service per class whose id is the fully-qualified class name
    App\:
        resource: '../src/'
        exclude:
            - '../src/DependencyInjection/'
            - '../src/Entity/'
            - '../src/Kernel.php'
```

</details>

<details>
<summary><strong>Manuellement</strong></summary>

```yaml
	b:
    class: App\Service\BService
  
	a:
    public: true
    class: App\Service\AService
    arguments:
      $bService: '@b'

  App\Controller\AppController:
    public: true
    arguments:
      - "@a"
    tags: [ 'controller.service_arguments' ]

	App\Service\BService:
    alias: 'b'
```

On va se concentrer sur cette deuxième version , car **explicit is better than implicit**

</details>

---

### Comment voir le container ?

Dans le dossier `var/cache/dev`, on peut voir un fichier `App_KernelDevDebugContainer.php` qui fait un alias vers un des dossiers `ContainerXXXXX/App_KernelDevDebugContainer.php`

Le dossier `ContainerXXXXX` a beaucoup de fichiers et ils sont tous référencés dans le `DebugContainer`.

```php
$this->fileMap = [
            'App\\Controller\\AppController' => 'getAppControllerService',
            'Symfony\\Bundle\\FrameworkBundle\\Controller\\RedirectController' => 'getRedirectControllerService',
            'Symfony\\Bundle\\FrameworkBundle\\Controller\\TemplateController' => 'getTemplateControllerService',
            'a' => 'getAService',
            'cache.app' => 'getCache_AppService',
            'cache.app_clearer' => 'getCache_AppClearerService',
            'cache.global_clearer' => 'getCache_GlobalClearerService',
            'cache.system' => 'getCache_SystemService',
            'cache.system_clearer' => 'getCache_SystemClearerService',
            'cache_warmer' => 'getCacheWarmerService',
            'console.command_loader' => 'getConsole_CommandLoaderService',
            'container.env_var_processors_locator' => 'getContainer_EnvVarProcessorsLocatorService',
            'container.get_routing_condition_service' => 'getContainer_GetRoutingConditionServiceService',
            'error_controller' => 'getErrorControllerService',
            'routing.loader' => 'getRouting_LoaderService',
            'services_resetter' => 'getServicesResetterService',
        ];
```

Premier constat : il n’y a pas le service `b`, pourquoi ?

---

Tout simplement parce que `b`, par défaut est déclaré en temps que service privé. En allant voir le fichier `getAService` on voit le code suivant :

```php
public static function do($container, $lazyLoad = true)
    {
        include_once \dirname(__DIR__, 4).'/src/Service/AService.php';
        include_once \dirname(__DIR__, 4).'/src/Service/BService.php';

        $a = new \App\Service\BService();
        $a->setLogger(($container->privates['logger'] ?? ($container->privates['logger'] = new \Symfony\Component\HttpKernel\Log\Logger())));

        return $container->services['a'] = new \App\Service\AService($a);
    }
```

Vu que le service b n’est utilisé par personne d’autre on voit qu’il n’a pas de fichier dédié à lui.

<details>
<summary>on ajoute un nouveau service qui a en constructeur `BService`</summary>

```yaml
App\Service\A2Service:
  public: true
```

</details>

---

```php
public static function do($container, $lazyLoad = true)
{
    include_once \dirname(__DIR__, 4).'/src/Service/AService.php';

    return $container->services['a'] = new \App\Service\AService(($container->privates['b'] ?? $container->load('getBService')));
}
```

Ici on voit bien que le service B est chargé depuis une variable privates, ou instancié, et on retrouve le getBservice.php

```php
public static function do($container, $lazyLoad = true)
{
    include_once \dirname(__DIR__, 4).'/src/Service/BService.php';

    $container->privates['b'] = $instance = new \App\Service\BService();

    $instance->setLogger(($container->privates['logger'] ?? ($container->privates['logger'] = new \Symfony\Component\HttpKernel\Log\Logger())));

    return $instance;
}
```

Toutes ces infos pour montrer que toutes les manipulations du fichier `services.yaml` se traduisent à un moment dans le **Container.**

---

### Questions

<details>
<summary>Pourquoi PHP crée-t-il autant de fichiers et ne met pas tout le code dans un seul fichier ?</summary>

PHP est très bon en execution d’OpCode mais très mauvais en performances de transformation d’un fichier PHP en OpCode. Et l’opcache se fait par fichier, donc pour gagner en performances, c’est une inclusion en mode Just-In-Time
[https://youtu.be/sliLs1hTvBc?t=1703](https://youtu.be/sliLs1hTvBc?t=1703)

</details>

<details>
<summary>Pourquoi cette syntaxe pour un service ?</summary>

L'assignation d'une variable renvoie la variable. Et comme les services doivent dans la logique être des **singletons**, et donc avant de renvoyer l'instance elle est chargée dans le container.

</details>

<details>
<summary>Qui est en charge de faire tout ça ?</summary>

Le **compiler**

</details>

---

## Compiler

Le compiler est le bloc qui permet de construire les différentes parties du container. C'est un élément essentiel au fonctionnement de Symfony.

Chaque compilation fait un appel à plusieurs `compiler passes`, classes qui ont pour objectif de définir les règles de construction. Ces classes de construction sont définies pour la plupart dans le composant `DependencyInjection` mais peuvent être définies par les développeurs.

### Comment fait-on cela ?

Le compilerPass n’est qu’une classe qui implémente la `CompilerPassInterface`,

```php
class DemoPass implements CompilerPassInterface
{
    public function process(ContainerBuilder $container){}
}
```

Il suffit ensuite d’ajouter le compilerPass créé dans le kernel du projet :

```php
class Kernel extends BaseKernel
{
    use MicroKernelTrait;

    protected function build(ContainerBuilder $container)
    {
        $container->addCompilerPass(new DemoPass());

    }
}
```

{{< figure src="/formations/entreprise/images/symfony_di_02.png" width="80%" align="center" >}}

---

### À quoi ça sert ?

Prenons par exemple l’interface suivante :

```php
interface SenderInterface
{
    public function send($message);
}
```

Cette interface est utilisée pour déclarer des “canaux” d’alerte, et on en a 2 :

```php
class Slack implements SenderInterface
{
    public function send($message)
    {
        dump("send to Slack : " . $message);
    }
}
```

```php
class Mail implements SenderInterface
{
    public function send($message)
    {
        dump("send to Mail : " . $message);
    }
}
```

On souhaite faire un outil qui permette d’envoyer une notification par tous les channels en cas d’erreur.

---

#### Première version du service

```php
class Notifier
{
		public function __construct(private Slack $slack, private Mail $mail){
				
		}
    public function sendToAll($message)
    {
			$this->slack->send($message);
			$this->mail->send($message);
    }
}
```

Compilé on obtient :

```php
return $container->privates['App\\Services\\Notifications\\Notifier'] = 
                    new \App\Services\Notifications\Notifier(
                        new \App\Services\Notifications\Slack(), 
                        new \App\Services\Notifications\Mail()
                    );
```

ça marche ! 👌  MAIS….

- On ne peut pas ajouter simplement un nouveau service 😭
- On peut encore moins en supprimer un 😭
On décide donc d’utiliser un tableau de services

---

#### Seconde version du service

Cette fois on a compris l’intérêt d’un tableau :

```php
class Notifier {

		private $channels = [];

    public function __construct(Slack $slack, Mail $mail)
    {
        $this->channels[] = $slack;
        $this->channels[] = $mail;
    }

    public function sendToAll($message)
    {
        foreach ($this->channels as $channel) {
            $channel->send($message);
        }
    }
}
```

Coté container rien ne change, mais c’est mieux ! 🪴 MAIS….

- si on veut ajouter d’autres senders, comment fait-on?

---

#### Troisième (et dernière 🤞) version du service

On va tagger un service ! Pour cela, soit on va tagger tous les services 1 par 1 dans le services.yaml

```yaml
App\Services\Notifications\Mail:
	  tags:
		    - "notifier_service"

App\Services\Notifications\Slack:
    tags:
        - "notifier_service"
```

Soit on va carrément aller dans le Kernel et rajouter une ligne dans le builder :

```php
protected function build(ContainerBuilder $container)
    {

        $container->registerForAutoconfiguration(SenderInterface::class)
            ->addTag('notifier_service');
...
```

---

À partir de là, on va rajouter une méthode addChannel dans notre Notifier

```php
public function addChannel(SenderInterface $sender)
    {
        $this->channels[] = $sender;
    }
```

et ajouter à notre compilerPass **les règles** de compilation :

```php
public function process(ContainerBuilder $container){
    //On récupère le service notifier s'il existe
    if (!$container->has(Notifier::class)) {
        return;
    }
    $definition = $container->findDefinition(Notifier::class);

    //On vient récupérer tous les services qui ont le tag
    $taggedServices = $container->findTaggedServiceIds('notifier_service');

    foreach ($taggedServices as $id => $tags) {
        // On ajoute une définition à la compilation
        $definition->addMethodCall('addChannel', [new Reference($id)]);
    }
}
```

Coté Container on obtient ça :

```php
$container->privates['App\\Services\\Notifications\\Notifier'] = $instance = new \App\Services\Notifications\Notifier();

$instance->addChannel(new \App\Services\Notifications\Mail());
$instance->addChannel(new \App\Services\Notifications\Slack());
```

Et là c’est le feu 🔥 !

---

*J’ai menti, depuis SF4, on est encore mieux :*

#### Version bonus

On modifie le constructeur de **Notifier**

```php
class Notifier
{

    public function __construct(private $channels = []){}
...
}
```

et on modifie le fichier services.yaml :

```yaml
services:
	_instanceof:
	    App\Services\Notifications\SenderInterface:
		      tags: ['notifier_service'] # pour tagger automatiquement
	
	App\Services\Notifications\Notifier:
	    arguments:
		      - !tagged_iterator notifier_service # Pour récupérer un iterrateur 
```

<details>
<summary>Résultat</summary>

```php
return $container->privates['App\\Services\\Notifications\\Notifier'] = new \App\Services\Notifications\Notifier(new RewindableGenerator(function () use ($container) {
  yield 0 => ($container->privates['App\\Services\\Notifications\\Mail'] ?? ($container->privates['App\\Services\\Notifications\\Mail'] = new \App\Services\Notifications\Mail()));
  yield 1 => ($container->privates['App\\Services\\Notifications\\Slack'] ?? ($container->privates['App\\Services\\Notifications\\Slack'] = new \App\Services\Notifications\Slack()));
        }, 2));
```

</details>

---

## Configuration et Extensions

Ces notions ne seront pas plus approfondies, mais concrètement, la configuration vient s’ajouter aux Bundles pour définir comment celui-ci est configuré :

```php
class Configuration implements ConfigurationInterface
{
    public function getConfigTreeBuilder()
    {
        $treeBuilder = new TreeBuilder('acme_social');

        $treeBuilder->getRootNode()
            ->children()
                ->arrayNode('twitter')
                    ->children()
                        ->integerNode('client_id')->end()
                        ->scalarNode('client_secret')->end()
                    ->end()
                ->end() // twitter
            ->end()
        ;

        return $treeBuilder;
    }
}
```

à partir de là, il est possible de charger une configuration yaml/xml/autre via une extension de bundle :

```php
// src/Acme/SocialBundle/DependencyInjection/AcmeSocialExtension.php
// ...
public function load(array $configs, ContainerBuilder $container)
{
    $configuration = new Configuration();
    $config = $this->processConfiguration($configuration, $configs);

    $definition = $container->getDefinition('acme.social.twitter_client');
    $definition->replaceArgument(0, $config['twitter']['client_id']);
    $definition->replaceArgument(1, $config['twitter']['client_secret']);
}
```

---

## Des questions ?
