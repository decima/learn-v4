---
title: "Docker Lessons — Dockerfile, Image and Container"
type: "1_course"
weight: 10
slides: false
---

> Ce qui tue, c'est l'espoir.

_Sacha Guitry - à propos de Docker_

## Dive into docker logic

Docker is a software that performs operating-system-level virtualization. it main purpose is to containerize applications and services.

This lesson will treat about three points : Dockerfile, Image and then Container.

![Dockerfile, Image and Container logic](/formations/entreprise/images/docker-logic.png)

> an analogy to programming, a dockerfile is your code, the image is the built code (the program), and a container is the running program.

Why using docker:

- you can easily ship your application
- you can easily make load balancing between containers and deploy an army of programs
- anyone can work in the same environment as you ( even if you're on a mac.)
- it's cool ( _despite Sacha Guitry's thoughts_ )

Let's start with a concreet example:

```bash
docker run hello-world
```

outputs the first time:

```text
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
1b930d010525: Pull complete
Digest: sha256:2557e3c07ed1e38f26e389462d03ed943586f744621577a99efb77324b0fe535
Status: Downloaded newer image for hello-world:latest

Hello from Docker!
This message shows that your installation appears to be working correctly.
```

what did it happened?

This part tells you you _pulled_ an image named `hello-world:latest`.

```text
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
1b930d010525: Pull complete
Digest: sha256:2557e3c07ed1e38f26e389462d03ed943586f744621577a99efb77324b0fe535
Status: Downloaded newer image for hello-world:latest
```

and then the image _ran_ and showed you `Hello from Docker!`

And then great job, you ran your first container.

## Image

An image is the build of a dockerfile. You need an image to run a container.
A registry is a _remote_ server for storing your images and make them available for others. The most used registry is the [docker hub](https://hub.docker.com/).
If you need to upload a public image that is less than 5GB you can put them on the docker hub.

An image is named :

```text
[registry/][group/]image[:tag]
```

A tag is commonly used for versionning. The default tag is `latest`, the default registry is `hub.docker.com` and the default group is `_`
For example:

```bash
ubuntu
```

This image is the `ubuntu:latest` (also tagged `18.04`, `bionic-20181204`, `bionic`) hosted on the docker hub.

```bash
php:fpm
```

this image is the `php` tagged as `fpm` (also tagged `7.3.1-fpm-stretch`, `7.3-fpm-stretch`, `7-fpm-stretch`, `fpm-stretch`, `7.3.1-fpm`, `7.3-fpm`, `7-fpm`)

```bash
decima/cryptoflux:1.0
```

this `cryptoflux` image is created by `decima` and is at version `1.0`.

```bash
docker.elastic.co/elasticsearch/elasticsearch:6.5.4
```

_on the registry `docker.elastic.co/` you have the `elasticsearch` group and you get the image `elasticsearch` tagged `6.5.4`_

### inheritance

An image is always created from an image (except for _scratch_). It's like inheritance in programming.

Let's take the example of gradle 5.1.

![Docker image inheritance — Gradle 5.1](/formations/entreprise/images/docker-inheritance.png)

No one use the scratch image (unless you're in a ultra-optimization-nazi mood).

### Common images

This is a non-exhaustive list of common images you may need for your projects :

- ubuntu : a base os image.
- alpine : an os image based on alpine, a lightweight linux ( ⚠️ this is not an ubuntu based image, but very lightweight : 4,41MB)
- php
- postgres
- mongodb
- openjdk
- gradle
- node
- docker (yes if you need an image that contains docker... 🤔 )
- docker.elastic.co/elasticsearch/elasticsearch (**no latest tag** check the version at https://www.docker.elastic.co/ )

### handling images

#### pull

You pull an image from regitry to your own docker app at **the given moment**.

syntax:

```text
docker pull [OPTIONS] name[:tag]
```

> ⚠️ be careful when you pull an image: for example, if you pulled `php:7` 1 year ago, this tag referred to php version `7.2`, and if you don't pull it again, it will still stay as 7.2 on your computer. to use a newer version, you'll have to pull again `php:7`. To avoid this problem, don't use too generic versions, or `latest` — unless you know what you are doing.

**⚠️ A TAG CAN BE REWRITTEN ⚠️**

let's start by pulling an `ubuntu` image on `18.04`:

```bash
docker pull ubuntu:18.04
```

#### Listing images

You can have a list of your pulled images:

```bash
docker images
```

this outputs a list of images:

```text
REPOSITORY                                        TAG                 IMAGE ID            CREATED             SIZE
php                                               7.1                 7095262d9dcf        6 days ago          358MB
php                                               7.1.26              7095262d9dcf        6 days ago          358MB
php                                               7                   41d814f0c01c        6 days ago          367MB
php                                               7.3                 41d814f0c01c        6 days ago          367MB
php                                               latest              41d814f0c01c        6 days ago          367MB
node                                              latest              72ff1a4450d9        8 days ago          898MB
hello-world                                       latest              fce289e99eb9        2 weeks ago         1.84kB
php                                               7.1.25              d05d5e5fa119        2 weeks ago         358MB
mariadb                                           latest              4f2e75647d2a        2 weeks ago         366MB
ubuntu                                            18.04               1d9c17228a9e        2 weeks ago         86.7MB
ubuntu                                            latest              1d9c17228a9e        2 weeks ago         86.7MB
alpine                                            latest              3f53bb00af94        3 weeks ago         4.41MB
```

you have the list of all the images you have on your docker, with their tags, the unique image id, a creation date and a size. This way you can check how old is the image. And you can see the previously pulled `ubuntu 18.04`.

If you check the image ID of php 7.3, 7 and latest, you will find the same id, because it is the same image. if you check php 7.1 and 7.1.26 (latest 7.1 release) you have the same ids, created 6 days ago, but not with the 7.1.25 which as been created 2 weeks ago.

#### removing an image

```bash
docker image rm IMAGE[:TAG]
```

this will remove the image.

#### remove all unused images

to remove all unused images

```bash
docker image prune
```

This will remove all unused images.

#### tag an image

For some needs (like uploading a new image, or keep a certain version), you can tag an already existing image.

```bash
docker image tag image1 image2
```

( `docker tag image1 image2` is an alias of this command)

for example:
`docker image tag php:7 myphp:1` will show me

```text
REPOSITORY                                        TAG                 IMAGE ID            CREATED             SIZE
myphp                                             1                   41d814f0c01c        6 days ago          367MB
php                                               7                   41d814f0c01c        6 days ago          367MB
```

as you can see, it has the same image id and the **same creation date**.

#### Log to a different registry

For pulling and pushing some images from private registries, you need to login

```bash
docker login [REGISTRY_ADDRESS:5000]
```

This way, it knows wich credentials to use when you get a image from the registry.

#### push an image

first thing to do when pushing an image is to login into the registry you want to push the image ( If the registry requires authentication )

```bash
docker login [REGISTRY_ADDRESS:5000]
```

you don't need to specify a registry address if you plan on pushing the image on the docker hub.

after this, you need to retag your image to prefix it with the registry adress
let's say you have a registry at [registry.h91.co](https://registry.h91.co/).

```bash
docker tag myphp:1 registry.h91.co/custom_php:7
```

and then you will have to push the image:

```bash
docker push IMAGE[:TAG]
```

in our case, `docker push registry.h91.co/custom_php:7`

## Dockerfile

> A dockerfile is the declaration of an image. It is the process to build the run-able image.

For this example we will use a basic app that is a web counter.
To begin, create a folder with 5 files: the 4 files you can find on [this gist](https://gist.github.com/decima/f8ea2cc367404fb34362c1b87d533302) + a empty file name `dockerfile`.

> Every line in a dockerfile is a stage of build of an image. And as you'll see later, you can create your own stages.

### Instructions

This is a list of most common instructions to run your app.

#### FROM

> As previously seen, an image is always based on image. The `FROM` instruction gives you this informations.
> You can use it like this `FROM ubuntu:18.04`

for your example, we will use the `php-fpm` image:

```dockerfile
FROM php:fpm
```

This will use the php on its latest version with FPM preconfigured.

##### Multi-stages build

> A multistage build is a build that will use multiple images to separate build steps
> when you use the `FROM` instruction, you can specify a stage name `FROM ubuntu:18.04 as my-staging-step`

For our example, we will work with two stages: the building part for composer and the running stage for php.

```dockerfile
FROM composer AS builder

#instructions for build go here


FROM php:fpm AS runner

#instructions for run go here
```

### LABEL

> Labels are useful to indicate textual informations: for example you can add the maintainer name and a description. But you can also create as much labels as you want.

```dockerfile
FROM composer AS builder
LABEL maintainer="John Doe"
LABEL version="1.0"
LABEL description="This text illustrates \
that label-values can span multiple lines."

#instructions for build go here

FROM php:fpm AS runner

#instructions for run go here
```

### WORKDIR

> The `WORKDIR` instruction let you change directory during build and if the folder doesn't exist, it is created.

During the building stage, we will work in the folder build, and in the running stage, we will work in /mysite

```dockerfile
FROM composer AS builder
LABEL maintainer="John Doe"
LABEL version="1.0"
LABEL description="This text illustrates \
that label-values can span multiple lines."

WORKDIR /build

#instructions for build go here

FROM php:fpm AS runner

WORKDIR /mysite

#instructions for run go here
```

### COPY

> `COPY` can copy files from the host machine to the image, or between two stages of an image.
>
> using the `--from=<stage>`, you can pick files from another stage to your needs.

For our example, in the build stage we will copy our current directory, and in our run stage, we will copy from the build stage the vendor folder.

```dockerfile
## BUILD STAGE
FROM composer AS builder
LABEL maintainer="John Doe"
LABEL version="1.0"
LABEL description="This text illustrates \
that label-values can span multiple lines."

WORKDIR /build
COPY . /build

## RUNNING STAGE
FROM php:fpm AS runner
WORKDIR /mysite
COPY --from=builder /build/vendor /mysite/vendor
```

### ADD

> `ADD` copy a file from the host machine to the container. If the given file is a zip archive, it will copy it and unzip it.
>
> The main differences between `ADD` and `COPY` are the fact that `ADD` cannot copy between stages, and the fact that if you `ADD` an archive, it will unzip it and if the given file is an url, docker will download it at the given destination
>
> If the given source is a link to a zip archive, it will download it but **it will not unzip it**.

In our example, we will add the current folder in our `/mysite` folder.

```dockerfile
## BUILD STAGE
FROM composer AS builder
LABEL maintainer="John Doe"
LABEL version="1.0"
LABEL description="This text illustrates \
that label-values can span multiple lines."

WORKDIR /build
COPY . /build

## RUNNING STAGE
FROM php:fpm AS runner
WORKDIR /mysite
COPY --from=builder /build/vendor /mysite/vendor
ADD ./* /mysite
```

### RUN

> The `RUN` instruction is one of the most important instructions. It let you run a command during the building of the image.
>
> **MOST IMPORTANT**
>
> Every line of the dockerfile is cached on re-build (if it isn't changed). Group the instructions of `RUN` to optimize layers and caching.

For the builder part, we will just run a composer install to create the vendor folder.

```dockerfile
## BUILD STAGE
FROM composer AS builder
LABEL maintainer="John Doe"
LABEL version="1.0"
LABEL description="This text illustrates \
that label-values can span multiple lines."

WORKDIR /build
COPY . /build

RUN composer install
```

And for the Running Stage, we will do a little bit more:

- update apt-get cache
- installing nginx
- changing permissions for www-data of our project in the docker.

Because PHP can't run alone, we added a nginx inside the docker, on next chapters, we will see more about networks.

```dockerfile
## RUNNING STAGE
FROM php:fpm AS runner
WORKDIR /mysite
ADD . /mysite
COPY --from=builder /build/vendor /mysite/vendor

# Multiple command can be chained using `&&` and if you want to make a multiline commands, you can backslash `\` the end of each lines
RUN apt-get update -y \
    && apt-get install -y nginx

COPY nginx.conf /etc/nginx/sites-enabled/default
COPY entrypoint.sh /etc/entrypoint.sh
RUN chown -R www-data:www-data /mysite \
    && chown -R www-data:www-data ${APP_STORAGE} \
    && chmod -R 777 ${APP_STORAGE} \
    && touch ${APP_STORAGE}${APP_DB} \
    && chmod a+x /etc/entrypoint.sh
```

### ENV

> with `ENV` instruction you can set an environment variable.

in our script we add to the running stage an environment variable named APP_STORAGE

```dockerfile
ENV APP_STORAGE="/data"
ENV APP_DB="/counter.txt"
```

> from the moment that the environment variable is set, it is usable.

### VOLUME

> the `VOLUME` instruction is used to declare volumes - a partition shared. If you don't specify a volume on run, it will generate an anonymous one. It also creates a new folder if it does not exists.

```dockerfile
ENV APP_STORAGE="/data"
ENV APP_DB="/counter.txt"
VOLUME [ "/data" ]
```

### EXPOSE

> the `EXPOSE` instruction is used to declare ports that will be usable on the url.

We need to expose the port 80 for our needs:

```dockerfile
EXPOSE 80
```

### ENTRYPOINT and CMD

> The entrypoint is the command that will run on when the container is started.
> This is the executable of the command.
> The default entrypoint is `/bin/sh -c`

> the cmd is the command that also will run on when the container is started
> But in reality the cmd is what is run using the entrypoint. The main difference is that when you specify the `CMD` it will use the entrypoint. So if your cmd is `bash` it will really run `/bin/sh -c bash` on docker start. The `CMD` value can be rewritten on image run.

For our case, we won't run commands in our script, so we can simply add:

```dockerfile
ENTRYPOINT ["/etc/entrypoint.sh"]
```

And we are ready to have the full file:

```dockerfile
## BUILD STAGE
FROM composer AS builder
LABEL maintainer="John Doe"
LABEL version="1.0"
LABEL description="This text illustrates \
that label-values can span multiple lines."

WORKDIR /build
COPY . /build

RUN composer install

## RUNNING STAGE
FROM php:fpm AS runner
WORKDIR /mysite
ADD . /mysite
COPY --from=builder /build/vendor /mysite/vendor

RUN apt-get update -y \
    && apt-get install -y nginx

ENV APP_STORAGE="/data"
ENV APP_DB="/counter.txt"

ADD nginx.conf /etc/nginx/sites-enabled/default
ADD entrypoint.sh /etc/entrypoint.sh

VOLUME [ "/data" ]

RUN chown -R www-data:www-data /mysite \
    && chown -R www-data:www-data ${APP_STORAGE} \
    && chmod -R 777 ${APP_STORAGE} \
    && touch ${APP_STORAGE}${APP_DB} \
    && chmod a+x /etc/entrypoint.sh

EXPOSE 80

ENTRYPOINT ["/etc/entrypoint.sh"]
```

### Build

> Before using the dockerfile as an image, you have to build it. For this, the simple command is
>
> ```bash
> docker build /path/to/folder
> ```
>
> (the most common practice is to build inside the dockerfile folder and add `.` instead of the global path.)
> To add a tag on build, you can do:
>
> ```bash
> docker build -t [REGISTRY/][GROUP/]IMAGE[:tag1] -t [REGISTRY2/][GROUP2/]IMAGE2[:tag2] .
> ```

For our example, we will call our image `mycounter` and because it's version 1, we will tag it as 1 and set it in our registry

```bash
docker build -t registry.agoods.fr/projects/mycounter:1 -t registry.agoods.fr/projects/mycounter .
```

we explicitly tag the project in the version 1 and to help others, we also tag it as latest tag.
**Don't forget the last dot!**

If you want to check if the image exist, you can run a `docker images` and you'll see:

```text
REPOSITORY                                        TAG                 IMAGE ID            CREATED             SIZE
registry.agoods.fr/projects/mycounter             1                   a10953561668        7 seconds ago       424MB
registry.agoods.fr/projects/mycounter             latest              a10953561668        7 seconds ago       424MB
```

as you can see the two images have the same id, they are identical.

## Container

> A Container is a running instance of our image.

As seen previously, we created a new image, we will run our image :

```bash
docker run -d -p 9080:80 -e APP_DB=data.txt --name mycounter -v $PWD/storage:/data registry.agoods.fr/projects/mycounter
```

go to your browser on `http://localhost:9080/` and you will be able to try your new app.
In the next part of this tutorial we will detail some arguments of this command.

### ps

> You can use `docker ps` to list the running containers, and with the `-a` argument, you will also see the existing containers stopped.

```bash
docker ps -a

CONTAINER ID        IMAGE                                      COMMAND                  CREATED             STATUS                        PORTS                            NAMES
21efb384648e        registry.agoods.fr/projects/mycounter      "/etc/entrypoint.sh"     26 minutes ago      Up 26 minutes                 9000/tcp, 0.0.0.0:1980->80/tcp   mycounter
b1d488e83d2e        78b70183b721                               "/bin/sh -c 'chown -…"   36 minutes ago      Exited (1) 36 minutes ago                                      priceless_margulis
```

### manage containers

these are the common commands to manage already existing containers, you can use either the `CONTAINER ID` or the `NAMES`

```bash
docker start   <CONTAINER>
docker stop    <CONTAINER>
docker rm      <CONTAINER>
docker restart <CONTAINER>
```

### create (run)

> The create command is the command used to create a new container. The main difference with run is that run will also start in attached mode your container.

## Tips

### Command line

#### need help?

any docker command can print you help using `--help`.

```sh
docker images --help
```

#### prune, rm, inspect, ls

When you work with docker, you can work with any management command `image`, `network`, `node`, `volume`, `container`, (and more) has the same set of syntax commands:

- `ls` for listing:

```bash
docker image ls
```

- `inspect` to get more information:

```bash
docker volume inspect VOLUME_NAME
```

- `prune` to clean unused resources:

```bash
docker network prune
```

- `rm` to remove a resource:

```bash
docker container rm running_instance
```

This is the list of all management commands:

```text
Management Commands:
  builder     Manage builds
  config      Manage Docker configs
  container   Manage containers
  engine      Manage the docker engine
  image       Manage images
  network     Manage networks
  node        Manage Swarm nodes
  plugin      Manage plugins
  secret      Manage Docker secrets
  service     Manage services
  stack       Manage Docker stacks
  swarm       Manage Swarm
  system      Manage Docker
  trust       Manage trust on Docker images
  volume      Manage volumes
```
